#!/usr/bin/env python3
"""Contrasta el diagrama físico con los scripts en PostgreSQL temporal."""

import getpass
import os
from pathlib import Path
import re
import shlex
import socket
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DIAGRAMA = ROOT / 'diagramas/actualizados/05-esquema-fisico.mmd'
TABLAS = {'articulo', 'usuario', 'cliente', 'venta', 'direccion'}
FOREANEAS = {
    ('cliente', 'clave', 'usuario', 'clave'),
    ('venta', 'articuloclave', 'articulo', 'clave'),
    ('venta', 'claveventa', 'cliente', 'clave'),
    ('direccion', 'ventaarticuloclave', 'venta', 'articuloclave'),
}


def ejecutar(args, env):
    resultado = subprocess.run([str(x) for x in args], env=env, text=True,
                               capture_output=True, timeout=90)
    if resultado.returncode:
        raise RuntimeError(f'Falló {Path(str(args[0])).name}: {resultado.stderr.strip()}')
    return resultado.stdout


def puerto_libre():
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


def columnas_diagrama():
    columnas, primarias, marcas_fk = {}, set(), set()
    tabla = None
    for linea in DIAGRAMA.read_text(encoding='utf-8').splitlines():
        inicio = re.fullmatch(r'\s*(ARTICULO|USUARIO|CLIENTE|VENTA|DIRECCION)\s*\{\s*', linea)
        if inicio:
            tabla = inicio.group(1).lower()
            continue
        if tabla and linea.strip() == '}':
            tabla = None
            continue
        if not tabla:
            continue
        campo = re.fullmatch(r'\s*(varchar|date|float4|int4|int2|text)\s+(\w+)'
                             r'(?:\s+(PK|FK|PK,FK))?\s+"([^"]+)"\s*', linea)
        if not campo:
            raise RuntimeError(f'No se pudo interpretar la columna del diagrama: {linea.strip()}')
        tipo, nombre, marcas, detalle = campo.groups()
        if tipo == 'varchar':
            longitud = re.match(r'(\d+),', detalle)
            if not longitud:
                raise RuntimeError(f'Falta longitud de {tabla}.{nombre}')
            tipo_sql = f'character varying({longitud.group(1)})'
        else:
            tipo_sql = {'date': 'date', 'float4': 'real', 'int4': 'integer',
                        'int2': 'smallint', 'text': 'text'}[tipo]
        if 'NOT NULL' in detalle:
            anulable = 'NO'
        elif re.search(r'\bNULL\b', detalle):
            anulable = 'YES'
        else:
            raise RuntimeError(f'Falta nulabilidad de {tabla}.{nombre}')
        llave = (tabla, nombre)
        if llave in columnas:
            raise RuntimeError(f'Columna repetida: {tabla}.{nombre}')
        columnas[llave] = (tipo_sql, anulable)
        if marcas and 'PK' in marcas:
            primarias.add(llave)
        if marcas and 'FK' in marcas:
            marcas_fk.add(llave)
    if {tabla for tabla, _ in columnas} != TABLAS:
        raise RuntimeError('El diagrama no contiene exactamente las cinco tablas esperadas')
    return columnas, primarias, marcas_fk


def main():
    esperado, pk_esperadas, marcas_fk = columnas_diagrama()
    env = {k: v for k, v in os.environ.items() if not k.startswith('PG')}
    bindir = Path(ejecutar(['pg_config', '--bindir'], env).strip())
    version = ejecutar([bindir/'initdb', '--version'], env).strip()
    if not re.search(r'\b16\.', version):
        raise RuntimeError('Se necesita PostgreSQL 16')
    with tempfile.TemporaryDirectory(prefix='oscar-esquema-') as carpeta:
        root = Path(carpeta)
        datos, sock = root/'postgres', root/'socket'
        sock.mkdir(mode=0o700)
        puerto = puerto_libre()
        ejecutar([bindir/'initdb', '-D', datos, '--no-locale', '--encoding=UTF8',
                  '--auth-local=trust', '--auth-host=reject'], env)
        opciones = (f'-k {shlex.quote(str(sock))} -p {puerto} '
                    '-c listen_addresses=127.0.0.1 -c unix_socket_permissions=0700')
        ejecutar([bindir/'pg_ctl', '-D', datos, '-l', root/'postgres.log', '-o', opciones, '-w', 'start'], env)
        try:
            psql = [bindir/'psql', '-X', '-h', sock, '-p', puerto, '-U', getpass.getuser(),
                    '-v', 'ON_ERROR_STOP=1']
            ejecutar([*psql, '-d', 'postgres', '-c', 'CREATE ROLE tiendasw_pruebas_app LOGIN'], env)
            ejecutar([*psql, '-d', 'postgres', '-c',
                      "CREATE DATABASE tiendasw_pruebas ENCODING 'UTF8' TEMPLATE template0"], env)
            for nombre in ('01_esquema.sql', '02_datos.sql', '03_permisos.sql', '04_verificacion.sql'):
                ejecutar([*psql, '-d', 'tiendasw_pruebas', '-f', ROOT/'script/pruebas'/nombre], env)
            consulta_columnas = """
                SELECT c.relname, a.attname, pg_catalog.format_type(a.atttypid, a.atttypmod),
                       CASE WHEN a.attnotnull THEN 'NO' ELSE 'YES' END
                FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
                JOIN pg_attribute a ON a.attrelid = c.oid
                WHERE n.nspname = 'public' AND c.relkind = 'r' AND a.attnum > 0 AND NOT a.attisdropped
                ORDER BY c.relname, a.attname
            """
            salida = ejecutar([*psql, '-d', 'tiendasw_pruebas', '-A', '-t', '-F', '|', '-c', consulta_columnas], env)
            columnas = {}
            for linea in salida.splitlines():
                tabla, nombre, tipo, anulable = linea.split('|')
                columnas[(tabla, nombre)] = (tipo, anulable)
            if columnas != esperado:
                diferencias = sorted((k, esperado.get(k), columnas.get(k))
                                     for k in esperado.keys() | columnas.keys() if esperado.get(k) != columnas.get(k))
                raise RuntimeError(f'Columnas distintas entre diagrama y base: {diferencias}')
            extras_sql = """
                SELECT count(*) FROM pg_constraint r
                JOIN pg_class c ON c.oid = r.conrelid
                JOIN pg_namespace n ON n.oid = c.relnamespace
                WHERE n.nspname = 'public'
                  AND (r.contype IN ('u','c','x') OR
                       (r.contype IN ('p','f') AND cardinality(r.conkey) <> 1))
            """
            extras = ejecutar([*psql, '-d', 'tiendasw_pruebas', '-A', '-t', '-c', extras_sql], env).strip()
            if extras != '0':
                raise RuntimeError('Hay restricciones adicionales o compuestas que requieren revisar el diagrama')
            consulta_restricciones = """
                SELECT r.contype, c.relname, a.attname, COALESCE(cf.relname, ''), COALESCE(af.attname, '')
                FROM pg_constraint r JOIN pg_class c ON c.oid = r.conrelid
                JOIN pg_namespace n ON n.oid = c.relnamespace
                JOIN pg_attribute a ON a.attrelid = c.oid AND a.attnum = r.conkey[1]
                LEFT JOIN pg_class cf ON cf.oid = r.confrelid
                LEFT JOIN pg_attribute af ON af.attrelid = cf.oid AND af.attnum = r.confkey[1]
                WHERE n.nspname = 'public' AND r.contype IN ('p','f')
                  AND cardinality(r.conkey) = 1
                ORDER BY r.contype, c.relname, a.attname
            """
            salida = ejecutar([*psql, '-d', 'tiendasw_pruebas', '-A', '-t', '-F', '|', '-c', consulta_restricciones], env)
            primarias, foraneas = set(), set()
            for linea in salida.splitlines():
                tipo, tabla, nombre, ref_tabla, ref_nombre = linea.split('|')
                if tipo == 'p':
                    primarias.add((tabla, nombre))
                else:
                    foraneas.add((tabla, nombre, ref_tabla, ref_nombre))
            if primarias != pk_esperadas or foraneas != FOREANEAS:
                raise RuntimeError(f'Restricciones inesperadas: PK={sorted(primarias)}, FK={sorted(foraneas)}')
            if marcas_fk != {(tabla, nombre) for tabla, nombre, _, _ in foraneas}:
                raise RuntimeError('Las marcas FK del diagrama no coinciden con la base')
            indices_sql = "SELECT indexname FROM pg_indexes WHERE schemaname = 'public' ORDER BY indexname"
            indices = set(ejecutar([*psql, '-d', 'tiendasw_pruebas', '-A', '-t', '-c', indices_sql], env).splitlines())
            if indices != {tabla + '_pkey' for tabla in TABLAS}:
                raise RuntimeError(f'Índices inesperados: {sorted(indices)}')
            print(f'OK: {version}; cuatro scripts ejecutados en una base temporal UTF-8.')
            print(f'OK: {len(TABLAS)} tablas, {len(columnas)} columnas y nulabilidad coinciden con el diagrama.')
            print(f'OK: {len(primarias)} PK, {len(foraneas)} FK y {len(indices)} índices de clave primaria.')
        finally:
            ejecutar([bindir/'pg_ctl', '-D', datos, '-m', 'fast', '-w', 'stop'], env)


if __name__ == '__main__':
    try:
        main()
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        print(f'Error al verificar el esquema: {error}', file=sys.stderr)
        sys.exit(1)
