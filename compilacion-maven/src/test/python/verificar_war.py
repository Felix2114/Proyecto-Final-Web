#!/usr/bin/env python3
"""Comprueba el WAR generado sin modificarlo ni necesitar un servidor."""

import io
from pathlib import Path
import struct
import sys
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[4]
WAR = ROOT / 'compilacion-maven/target/proyectoUII.war'
FACES = ('javax/faces/', 'jakarta/faces/', 'com/sun/faces/', 'org/apache/myfaces/')


def main():
    if not WAR.is_file():
        raise RuntimeError('No existe el WAR; ejecuta primero mvn clean verify')
    with ZipFile(WAR) as war:
        names = war.namelist()
        clases = [name for name in names if name.startswith('WEB-INF/classes/') and name.endswith('.class')]
        if not clases:
            raise RuntimeError('El WAR no contiene clases de la aplicación')
        for clase in clases:
            cabecera = war.read(clase)[:8]
            if len(cabecera) != 8 or cabecera[:4] != b'\xca\xfe\xba\xbe':
                raise RuntimeError(f'Clase inválida: {clase}')
            version = struct.unpack('>H', cabecera[6:8])[0]
            if version != 61:
                raise RuntimeError(f'{clase} no está compilada para Java 17: versión {version}')
        jars = sorted(name for name in names if name.startswith('WEB-INF/lib/') and name.endswith('.jar'))
        if len([name for name in jars if Path(name).name.startswith('postgresql-')]) != 1:
            raise RuntimeError('Debe haber exactamente un controlador PostgreSQL en el WAR')
        for jar in jars:
            with ZipFile(io.BytesIO(war.read(jar))) as biblioteca:
                for entrada in biblioteca.namelist():
                    if entrada.endswith('.class') and any(entrada.startswith(prefix) or '/' + prefix in entrada for prefix in FACES):
                        raise RuntimeError(f'El WAR contiene clases de Faces en {jar}: {entrada}')
        if any(name.startswith(tuple('WEB-INF/classes/' + prefix for prefix in FACES)) for name in names):
            raise RuntimeError('El WAR contiene clases de Faces en WEB-INF/classes')
        if 'META-INF/context.xml' in names:
            raise RuntimeError('Se encontró la configuración histórica de Tomcat')
        print(f'OK: {len(clases)} clases Java 17 (versión 61); sin clases Faces empaquetadas.')
        print('Bibliotecas incluidas: ' + ', '.join(Path(jar).name for jar in jars))


if __name__ == '__main__':
    try:
        main()
    except (OSError, BadZipFile, RuntimeError) as error:
        print(f'Error al verificar el WAR: {error}', file=sys.stderr)
        sys.exit(1)
