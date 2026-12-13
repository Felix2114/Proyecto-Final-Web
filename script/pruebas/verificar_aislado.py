#!/usr/bin/env python3
"""Verifica los scripts en un clúster PostgreSQL 16 temporal y sin TCP."""

import getpass
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
PORT = "55437"  # Solo afecta al nombre del socket dentro del directorio privado.


def command(args, env=None, check=True):
    result = subprocess.run(
        [str(arg) for arg in args],
        env=env,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=90,
        check=False,
    )
    if check and result.returncode:
        raise RuntimeError(f"Falló {Path(str(args[0])).name}: {result.stderr.strip()}")
    return result


def main():
    bindir = Path(command(["pg_config", "--bindir"]).stdout.strip())
    version = command([bindir / "initdb", "--version"]).stdout.strip()
    match = re.search(r"\b(\d+)\.", version)
    if not match or int(match.group(1)) != 16:
        raise RuntimeError(f"Se requiere PostgreSQL 16 para esta verificación; encontrado: {version}")

    # No heredar un servicio o conexión PostgreSQL del entorno del usuario.
    env = {key: value for key, value in os.environ.items() if not key.startswith("PG")}
    user = getpass.getuser()
    with TemporaryDirectory(prefix="proyecto-oscar-pg-") as temp:
        root = Path(temp)
        data = root / "data"
        socket = root / "socket"
        socket.mkdir(mode=0o700)
        command([
            bindir / "initdb", "-D", data, "--no-locale", "--encoding=UTF8",
            "--auth-local=trust", "--auth-host=reject",
        ], env=env)
        options = f"-k {shlex.quote(str(socket))} -p {PORT} -c listen_addresses='' -c unix_socket_permissions=0700"
        command([bindir / "pg_ctl", "-D", data, "-l", root / "server.log", "-o", options, "-w", "start"], env=env)

        def psql(database, *args, encoding="UTF8", role=user, check=True):
            local_env = {**env, "PGCLIENTENCODING": encoding}
            return command([
                bindir / "psql", "-X", "-h", socket, "-p", PORT, "-U", role,
                "-v", "ON_ERROR_STOP=1", "-d", database, *args,
            ], env=local_env, check=check)

        try:
            # El usuario y las contraseñas históricos se crean solo en este clúster temporal.
            psql("postgres", "-c", "CREATE DATABASE legacycheck ENCODING 'UTF8' TEMPLATE template0")
            psql("legacycheck", "-f", PROJECT / "script/creacion.sql")
            utf8 = psql("legacycheck", "-f", PROJECT / "script/llenado.sql", check=False)
            if utf8.returncode == 0 or "invalid byte sequence" not in utf8.stderr:
                raise RuntimeError("No se reprodujo el error esperado de codificación del llenado original")
            latin1 = psql("legacycheck", "-f", PROJECT / "script/llenado.sql", encoding="LATIN1", check=False)
            if latin1.returncode == 0 or "foreign key constraint" not in latin1.stderr:
                raise RuntimeError("No se reprodujo el error esperado de clave foránea del cliente")
            phones = psql("legacycheck", "-At", "-c", """
                BEGIN;
                INSERT INTO cliente (clave, nombreusuario, apellidop, apellidom, telefonof, telefonoc, correoe)
                VALUES ('opp026', 'Cliente', 'De', 'Prueba', '72-8-88-14', '72-5-33-66', 'prueba@example.invalid');
                SELECT char_length(telefonof), char_length(telefonoc) FROM cliente WHERE clave = 'opp026';
                ROLLBACK;
            """)
            if "10|10" not in phones.stdout:
                raise RuntimeError("No se verificaron las longitudes de los teléfonos originales")
            print("Originales: errores de codificación y clave foránea reproducidos; teléfonos de 10 caracteres aceptados.")

            # Solo para la prueba automatizada se usa trust sobre un socket privado y sin TCP.
            psql("postgres", "-c", "CREATE ROLE tiendasw_pruebas_app LOGIN")
            psql("postgres", "-c", "CREATE DATABASE tiendasw_pruebas ENCODING 'UTF8' TEMPLATE template0")
            for filename in ("01_esquema.sql", "02_datos.sql", "03_permisos.sql", "04_verificacion.sql"):
                psql("tiendasw_pruebas", "-f", HERE / filename)
                print(f"OK: {filename}")

            # Comparar columnas y restricciones con la estructura original, en ambas bases temporales.
            structure = """
                SELECT 'columna|' || table_name || '|' || ordinal_position || '|' || column_name || '|' ||
                       data_type || '|' || coalesce(character_maximum_length::text, '')
                  FROM information_schema.columns WHERE table_schema = 'public'
                UNION ALL
                SELECT 'restriccion|' || conrelid::regclass::text || '|' || contype::text || '|' ||
                       conname || '|' || pg_get_constraintdef(oid)
                  FROM pg_constraint
                 WHERE connamespace = 'public'::regnamespace AND contype IN ('p', 'f')
                 ORDER BY 1;
            """
            old_schema = psql("legacycheck", "-At", "-c", structure).stdout
            new_schema = psql("tiendasw_pruebas", "-At", "-c", structure).stdout
            if old_schema != new_schema:
                raise RuntimeError("El esquema de pruebas no coincide con el esquema histórico")
            print("OK: columnas, tipos y restricciones coinciden con el esquema histórico.")

            rows = psql("tiendasw_pruebas", "-At", "-c", "SELECT count(*) FROM articulo WHERE bajalogica=0", role="tiendasw_pruebas_app")
            if rows.stdout.strip() != "12":
                raise RuntimeError("El rol de aplicación no obtuvo los 12 artículos activos")
            for filename in ("01_esquema.sql", "02_datos.sql", "03_permisos.sql", "04_verificacion.sql"):
                blocked = psql("legacycheck", "-f", HERE / filename, check=False)
                if blocked.returncode == 0 or "tiendasw_pruebas" not in blocked.stderr:
                    raise RuntimeError(f"Falló la protección de base de datos de {filename}")
            repeated = psql("tiendasw_pruebas", "-f", HERE / "02_datos.sql", check=False)
            if repeated.returncode == 0:
                raise RuntimeError("Se esperaba que la carga duplicada se rechazara")
            count = psql("tiendasw_pruebas", "-At", "-c", "SELECT count(*) FROM articulo").stdout.strip()
            if count != "13":
                raise RuntimeError("Una carga duplicada alteró el conjunto de datos")
            print("OK: acceso del rol, protección de base y carga duplicada sin cambios parciales.")
            print(f"Validación completada con {version}; el clúster temporal será detenido y eliminado.")
        finally:
            command([bindir / "pg_ctl", "-D", data, "-m", "fast", "-w", "stop"], env=env)


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.TimeoutExpired, RuntimeError) as error:
        print(f"Error de verificación: {error}", file=sys.stderr)
        sys.exit(1)
