#!/usr/bin/env python3
"""Ejecuta fuentes originales en Tomcat, con JDBC modificado solo en una copia temporal."""

import getpass
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from urllib.error import URLError
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, build_opener
from zipfile import ZIP_DEFLATED, ZipFile

from verificar_cdi_aislado import Browser, Forms, run, unused_port

ROOT = Path(__file__).resolve().parents[4]
ORIGINAL = Path(os.environ.get('PROYECTO_ORIGINAL', str(ROOT.parent / 'Proyecto Original'))) / 'proyectoUII'
TOMCAT = Path(os.environ.get('TOMCAT_HOME', '/tmp/oscar-tomcat/apache-tomcat-9.0.98'))
JAVA_HOME = Path(os.environ.get('JAVA_HOME', '/usr/lib/jvm/java-17-openjdk-amd64'))


def crear_war(destino, clases, puerto):
    # La aplicación de referencia lleva valores JDBC embebidos. Cambiamos solo
    # esas constantes de su clase compilada, en la copia y nunca en el original.
    fuente = (ORIGINAL/'src/java/modelo/AccesoDatos.java').read_text(encoding='utf-8')
    cambios = {}
    nuevos = {'sUrl': f'jdbc:postgresql://127.0.0.1:{puerto}/tiendasw_pruebas',
              'sUsr': 'tiendasw_pruebas_app', 'sPwd': 'tiendasw_pruebas_app'}
    for variable, nuevo in nuevos.items():
        coincidencia = re.search(r'\b' + variable + r'\s*=\s*"([^"]+)"', fuente)
        if not coincidencia:
            raise RuntimeError('La configuración histórica no coincide con lo esperado')
        original = coincidencia.group(1).encode('utf-8')
        nuevo = nuevo.encode('utf-8')
        antes = b'\x01' + struct.pack('>H', len(original)) + original
        despues = b'\x01' + struct.pack('>H', len(nuevo)) + nuevo
        if antes in cambios and cambios[antes] != despues:
            raise RuntimeError('Las constantes JDBC compartidas requieren el mismo reemplazo')
        cambios[antes] = despues
    with ZipFile(destino, 'w', compression=ZIP_DEFLATED) as war:
        for archivo in (ORIGINAL/'web').rglob('*'):
            if archivo.is_file():
                war.write(archivo, str(archivo.relative_to(ORIGINAL/'web')))
        for jar in (ORIGINAL/'build/web/WEB-INF/lib').glob('*.jar'):
            war.write(jar, 'WEB-INF/lib/' + jar.name)
        for archivo in clases.rglob('*.class'):
            contenido = archivo.read_bytes()
            if archivo.name == 'AccesoDatos.class':
                for antes, despues in cambios.items():
                    if contenido.count(antes) != 1:
                        raise RuntimeError('No se pudo ajustar la conexión de la copia')
                    contenido = contenido.replace(antes, despues, 1)
            war.writestr('WEB-INF/classes/' + str(archivo.relative_to(clases)), contenido)


def campos(formulario):
    valores = {x['name']: x.get('value', '') for x in formulario['inputs']
               if x.get('name') and 'disabled' not in x and x.get('type') in ('hidden', 'text')}
    valores.update({x['attrs']['name']: x['value'] for x in formulario['textareas']
                    if x['attrs'].get('name') and 'disabled' not in x['attrs']})
    return valores


def resources(browser, html, page_url):
    fallos = []
    for resource in Forms(html).resources:
        url = urljoin(page_url, resource)
        if urlsplit(url).netloc != urlsplit(browser.base).netloc:
            continue
        try:
            browser.opener.open(url, timeout=5).close()
        except (OSError, URLError):
            fallos.append(urlsplit(url).path)
    return sorted(set(fallos))


def main():
    if not __debug__:
        raise RuntimeError('Ejecuta Python sin -O')
    if not (TOMCAT/'bin/bootstrap.jar').is_file() or not (ORIGINAL/'src/java').is_dir():
        raise RuntimeError('Se requiere TOMCAT_HOME de Tomcat 9.0.98 y Proyecto Original; consulta el README')
    env = {k: v for k, v in os.environ.items() if not k.startswith('PG')}
    env['JAVA_HOME'] = str(JAVA_HOME)
    version_java = subprocess.run([JAVA_HOME/'bin/java', '-version'], capture_output=True,
                                  text=True, timeout=15, env=env)
    version = version_java.stderr + version_java.stdout
    if version_java.returncode:
        raise RuntimeError('No se pudo consultar la versión de Java')
    if not re.search(r'version "17(?:\.|\")', version):
        raise RuntimeError('La comparación requiere JDK 17')
    bindir = Path(run(['pg_config', '--bindir'], env).strip())
    if not re.search(r'\b16\.', run([bindir/'initdb', '--version'], env)):
        raise RuntimeError('La comparación requiere PostgreSQL 16')
    with tempfile.TemporaryDirectory(prefix='oscar-original-') as carpeta:
        root = Path(carpeta)
        clases = root/'clases'
        clases.mkdir()
        bibliotecas = sorted((ORIGINAL/'build/web/WEB-INF/lib').glob('*.jar'))
        if not bibliotecas:
            raise RuntimeError('Faltan las bibliotecas originales de build/web/WEB-INF/lib')
        classpath = os.pathsep.join(map(str, bibliotecas + sorted((TOMCAT/'lib').glob('*.jar'))))
        fuentes = sorted((ORIGINAL/'src/java').rglob('*.java'))
        if not fuentes:
            raise RuntimeError('No se encontraron fuentes originales')
        run([JAVA_HOME/'bin/javac', '--release', '8', '-encoding', 'UTF-8', '-cp', classpath,
             '-d', clases, *fuentes], env)
        data, sock = root/'postgres', root/'socket'
        sock.mkdir(mode=0o700)
        pg_port, http_port = unused_port(), unused_port()
        if pg_port == http_port:
            raise RuntimeError('Puertos temporales coincidentes; vuelve a ejecutar')
        run([bindir/'initdb', '-D', data, '--no-locale', '--encoding=UTF8',
             '--auth-local=trust', '--auth-host=trust'], env)
        opciones = f"-k {shlex.quote(str(sock))} -p {pg_port} -c listen_addresses=127.0.0.1 -c unix_socket_permissions=0700"
        run([bindir/'pg_ctl', '-D', data, '-l', root/'postgres.log', '-o', opciones, '-w', 'start'], env)
        server = None
        resultados = {}
        try:
            psql = [bindir/'psql', '-X', '-h', sock, '-p', pg_port, '-U', getpass.getuser(), '-v', 'ON_ERROR_STOP=1']
            run([*psql, '-d', 'postgres'], env,
                "CREATE ROLE tiendasw_pruebas_app LOGIN;\nCREATE DATABASE tiendasw_pruebas ENCODING 'UTF8' TEMPLATE template0;\n")
            for nombre in ('01_esquema.sql', '02_datos.sql', '03_permisos.sql', '04_verificacion.sql'):
                run([*psql, '-d', 'tiendasw_pruebas', '-f', ROOT/'script/pruebas'/nombre], env)
            run([*psql, '-d', 'tiendasw_pruebas', '-c',
                 "UPDATE articulo SET fechasalida = DATE '2020-12-31' WHERE clave = 'SW00001'"], env)
            base = root/'tomcat'
            base.mkdir()
            shutil.copytree(TOMCAT/'conf', base/'conf')
            for nombre in ('webapps', 'logs', 'temp', 'work'):
                (base/nombre).mkdir()
            (base/'conf/server.xml').write_text(
                f'<Server port="-1"><Service name="Catalina"><Connector port="{http_port}" '
                'address="127.0.0.1" protocol="HTTP/1.1"/><Engine name="Catalina" defaultHost="localhost">'
                '<Host name="localhost" appBase="webapps" autoDeploy="false" deployOnStartup="true"/>'
                '</Engine></Service></Server>', encoding='utf-8')
            crear_war(base/'webapps/proyecto.war', clases, pg_port)
            cp = os.pathsep.join(map(str, (TOMCAT/'bin/bootstrap.jar', TOMCAT/'bin/tomcat-juli.jar')))
            args = [JAVA_HOME/'bin/java', '-Dcatalina.base=' + str(base), '-Dcatalina.home=' + str(TOMCAT),
                    '-Djava.io.tmpdir=' + str(base/'temp'),
                    '-Djava.util.logging.config.file=' + str(base/'conf/logging.properties'),
                    '-Djava.util.logging.manager=org.apache.juli.ClassLoaderLogManager',
                    '-cp', cp, 'org.apache.catalina.startup.Bootstrap', 'start']
            with (root/'tomcat.log').open('w') as log:
                server = subprocess.Popen([str(x) for x in args], env=env, stdout=log, stderr=subprocess.STDOUT)
                base_url = f'http://127.0.0.1:{http_port}/proyecto/'
                visitante = Browser(base_url)
                for _ in range(60):
                    if server.poll() is not None:
                        raise RuntimeError('Tomcat original terminó durante el arranque')
                    try:
                        status, pagina = visitante.request('/faces/index.xhtml', allow_error=True)
                        if status != 404:
                            break
                    except (URLError, TimeoutError):
                        pass
                    time.sleep(1)
                else:
                    raise RuntimeError('Tomcat original no estuvo disponible')
                resultados['inicio'] = {'http': status, 'marca': 'SOFT W' in pagina,
                    'recursos_fallidos': resources(visitante, pagina, urljoin(base_url, 'faces/index.xhtml'))}
                status, pagina = visitante.request('/faces/consultarCatalogo.xhtml', allow_error=True)
                resultados['catalogo_publico'] = {'http': status, 'articulo': 'SW00001' in pagina,
                    'fecha': '2020-12-31' in pagina,
                    'recursos_fallidos': resources(visitante, pagina, urljoin(base_url, 'faces/consultarCatalogo.xhtml'))}
                status, pagina = visitante.login('adminprueba', 'Prueba124')
                resultados['login_invalido'] = {'http': status, 'muestra_logout': 'Logout' in pagina,
                                                'muestra_error': 'mensajes' in pagina}
                _, pagina = visitante.request('/faces/index.xhtml')
                resultados['login_invalido']['identidad_posterior'] = 'adminprueba' in pagina
                status, pagina = visitante.login('ab', 'Prueba123')
                resultados['validacion_usuario_corto'] = {'http': status, 'muestra_error': 'mensajes' in pagina}
                admin, cliente = Browser(base_url), Browser(base_url)
                status, pagina = admin.login('adminprueba', 'Prueba123')
                resultados['login_admin'] = {'http': status, 'identidad': 'adminprueba' in pagina,
                                              'logout': 'Logout' in pagina}
                status, pagina = cliente.login('cliente01', 'Prueba123')
                resultados['login_cliente'] = {'http': status, 'identidad': 'cliente01' in pagina,
                                                'logout': 'Logout' in pagina}
                for browser, propio, ajeno in ((admin, 'adminprueba', 'cliente01'), (cliente, 'cliente01', 'adminprueba')):
                    status, pagina = browser.request('/faces/index.xhtml', allow_error=True)
                    resultados['sesion_' + propio] = {'http': status, 'propio': propio in pagina, 'ajeno': ajeno in pagina}
                status, pagina = visitante.request('/faces/articuloEdicion.xhtml', allow_error=True)
                resultados['url_directa_visitante'] = {'http': status, 'restringida': 'restringida' in pagina.lower(),
                                                       'campos': 'txtNombre' in pagina}
                status, pagina = cliente.request('/faces/articuloEdicion.xhtml', allow_error=True)
                resultados['url_directa_cliente'] = {'http': status, 'restringida': 'restringida' in pagina.lower(),
                                                     'campos': 'txtNombre' in pagina}
                status, pagina = cliente.request('/faces/consultarCatalogo.xhtml', allow_error=True)
                resultados['catalogo_cliente'] = {'http': status, 'articulo': 'SW00001' in pagina,
                                                  'botones_admin': 'Modificar' in pagina or 'Eliminar' in pagina}
                if os.environ.get('OSCAR_PAUSA_ORIGINAL') == '1':
                    if not sys.stdin.isatty():
                        raise RuntimeError('OSCAR_PAUSA_ORIGINAL requiere terminal interactiva')
                    print('URL de la copia original temporal:', base_url, flush=True)
                    input('Presiona Enter para continuar y eliminar los datos temporales... ')
                # Alta mediante el formulario original, con un artículo ficticio.
                try:
                    _, catalogo = admin.request('/faces/consultarCatalogo.xhtml')
                    formulario = next(f for f in Forms(catalogo).forms
                                      if any(x.get('type') == 'submit' and x.get('value') == 'Agregar' for x in f['inputs']))
                    valores = {x['name']: x.get('value', '') for x in formulario['inputs']
                               if x.get('name') and x.get('type') == 'hidden'}
                    boton = next(x for x in formulario['inputs'] if x.get('type') == 'submit' and x.get('value') == 'Agregar')
                    valores[boton['name']] = boton['value']
                    status, pagina = admin.request(formulario['attrs']['action'], valores, allow_error=True)
                    formulario = next(f for f in Forms(pagina).forms
                                      if any(x.get('name', '').endswith(':txtClave') for x in f['inputs']))
                    valores = campos(formulario)
                    datos = {'txtClave': 'SW00998', 'txtNombre': 'Producto seguro', 'txtMarca': 'Marca',
                             'txtCategoria': 'Software', 'txtPrecio': '99', 'txtExistencia': '3',
                             'txtFecha': '2020-12-31', 'txtRequisitosHW': 'Memoria',
                             'txtRequisitosSW': 'Sistema', 'txtDescripcion': 'Prueba aislada'}
                    for sufijo, valor in datos.items():
                        valores[next(k for k in valores if k.endswith(':' + sufijo))] = valor
                    boton = next(x for x in formulario['inputs'] if x.get('type') == 'submit' and x.get('value') == 'Agregar')
                    valores[boton['name']] = boton['value']
                    status, pagina = admin.request(formulario['attrs']['action'], valores, allow_error=True)
                    registro = run([*psql, '-d', 'tiendasw_pruebas', '-At', '-c',
                                    "SELECT count(*) FROM articulo WHERE clave='SW00998' AND bajalogica=0"], env).strip()
                    resultados['alta_admin'] = {'http': status, 'registro': registro == '1'}
                except (OSError, StopIteration, AssertionError, RuntimeError) as error:
                    resultados['alta_admin'] = {'comprobada': False, 'error': type(error).__name__}
                # Rechazo de una fecha imposible desde el formulario original.
                status, pagina = admin.seleccionar('Office 2010')
                formulario = next(f for f in Forms(pagina).forms
                                  if any(x.get('name', '').endswith(':txtFecha') for x in f['inputs']))
                valores = campos(formulario)
                valores[next(k for k in valores if k.endswith(':txtFecha'))] = '2020-02-30'
                boton = next(x for x in formulario['inputs'] if x.get('type') == 'submit' and x.get('value') == 'Modificar')
                valores[boton['name']] = boton['value']
                status, pagina = admin.request(formulario['attrs']['action'], valores, allow_error=True)
                registro = run([*psql, '-d', 'tiendasw_pruebas', '-At', '-c',
                                "SELECT fechasalida FROM articulo WHERE clave='SW00001'"], env).strip()
                resultados['fecha_invalida'] = {'http': status, 'almacenada': registro,
                                                'mensaje_visible': 'mensajes' in pagina}
                resultados['fechas'] = []
                for fecha in ('2019-06-15', '2020-12-31', '2021-01-01', '2020-02-29'):
                    status, pagina = admin.seleccionar('Office 2010')
                    formulario = next(f for f in Forms(pagina).forms
                                      if any(x.get('name', '').endswith(':txtFecha') for x in f['inputs']))
                    valores = campos(formulario)
                    id_fecha = next(k for k in valores if k.endswith(':txtFecha'))
                    mostrada_antes = valores[id_fecha]
                    valores[id_fecha] = fecha
                    boton = next(x for x in formulario['inputs'] if x.get('type') == 'submit' and x.get('value') == 'Modificar')
                    valores[boton['name']] = boton['value']
                    status, pagina = admin.request(formulario['attrs']['action'], valores, allow_error=True)
                    almacenada = run([*psql, '-d', 'tiendasw_pruebas', '-At', '-c',
                                      "SELECT fechasalida FROM articulo WHERE clave='SW00001'"], env).strip()
                    resultados['fechas'].append({'escrita': fecha, 'mostrada_antes': mostrada_antes,
                                                 'almacenada': almacenada, 'http': status})
                # El formulario histórico de baja usa YYYY (año por semana).
                run([*psql, '-d', 'tiendasw_pruebas', '-c',
                     "UPDATE articulo SET fechasalida = DATE '2020-12-31' WHERE clave='SW00001'"], env)
                status, pagina = admin.seleccionar('Office 2010', accion='Eliminar')
                formulario = next(f for f in Forms(pagina).forms
                                  if any(x.get('type') == 'submit' and x.get('value') == 'Eliminar' for x in f['inputs']))
                campo_fecha_baja = next(x for x in formulario['inputs']
                                        if x.get('name', '').endswith(':txtFecha'))
                resultados['fecha_mostrada_baja'] = campo_fecha_baja.get('value', '')
                valores = {x['name']: x.get('value', '') for x in formulario['inputs']
                           if x.get('name') and x.get('type') == 'hidden'}
                boton = next(x for x in formulario['inputs'] if x.get('type') == 'submit' and x.get('value') == 'Eliminar')
                valores[boton['name']] = boton['value']
                status, pagina = admin.request(formulario['attrs']['action'], valores, allow_error=True)
                registro = run([*psql, '-d', 'tiendasw_pruebas', '-At', '-c',
                                "SELECT bajalogica FROM articulo WHERE clave='SW00001'"], env).strip()
                resultados['baja'] = {'http': status, 'registro_conservado': registro == '1',
                                       'oculto': 'Office 2010' not in pagina}
                cookie = next((x.value for x in admin.cookies if x.name == 'JSESSIONID'), None)
                status, _ = admin.logout()
                _, pagina = admin.request('/faces/index.xhtml')
                resultados['logout'] = {'http': status, 'identidad_visible': 'adminprueba' in pagina,
                                        'cookie_previa': bool(cookie)}
                _, pagina_cliente = cliente.request('/faces/index.xhtml')
                resultados['logout']['cliente_permanece_autenticado'] = 'cliente01' in pagina_cliente
                if cookie:
                    peticion = Request(urljoin(base_url, 'faces/index.xhtml'), headers={'Cookie': f'JSESSIONID={cookie}'})
                    with build_opener().open(peticion, timeout=10) as respuesta:
                        pagina = respuesta.read().decode('utf-8', errors='replace')
                    resultados['logout']['cookie_anterior_autenticada'] = 'adminprueba' in pagina
                resultados['zona'] = os.environ.get('TZ', 'predeterminada')
                print(json.dumps(resultados, ensure_ascii=False, indent=2), flush=True)
        finally:
            if server is not None:
                server.terminate()
                try:
                    server.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    server.kill()
                    server.wait()
            run([bindir/'pg_ctl', '-D', data, '-m', 'fast', '-w', 'stop'], env)


if __name__ == '__main__':
    try:
        main()
    except (OSError, RuntimeError, AssertionError, StopIteration, subprocess.TimeoutExpired) as error:
        print(f'No se completó la comparación original: {error}', file=sys.stderr)
        sys.exit(1)
