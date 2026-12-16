#!/usr/bin/env python3
"""Ejercita CDI con PostgreSQL 16 y GlassFish temporales, aislados en loopback."""

import getpass
import hashlib
from html.parser import HTMLParser
from http.cookiejar import CookieJar
import os
from pathlib import Path
import re
import random
import shlex
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urljoin
from urllib.request import HTTPCookieProcessor, Request, build_opener
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[4]
WAR = ROOT / 'compilacion-maven/target/proyectoUII.war'
JAR = Path(os.environ.get('GLASSFISH_EMBEDDED_JAR', str(
    Path.home() / '.m2/repository/org/glassfish/main/extras/glassfish-embedded-web/7.1.1/glassfish-embedded-web-7.1.1.jar')))
JAVA = Path(os.environ.get('JAVA_HOME', '/usr/lib/jvm/java-17-openjdk-amd64')) / 'bin/java'
GLASSFISH_HOME = os.environ.get('GLASSFISH_HOME')


def run(args, env, stdin=None):
    result = subprocess.run([str(x) for x in args], input=stdin, text=True,
                            capture_output=True, env=env, timeout=90)
    if result.returncode:
        raise RuntimeError(f'Falló {Path(str(args[0])).name}: {result.stderr.strip()}')
    return result.stdout


def unused_port():
    with socket.socket() as connection:
        connection.bind(('127.0.0.1', 0))
        return connection.getsockname()[1]


def puerto_base_libre(excluidos):
    # Los puertos usados por create-domain --portbase, reservados simultáneamente
    # durante la comprobación. El dominio se vincula solo a loopback.
    offsets = (9, 37, 38, 39, 48, 66, 76, 80, 81, 86)
    for _ in range(100):
        base = random.randint(30000, 58000)
        if any(base + offset in excluidos for offset in offsets):
            continue
        sockets = []
        try:
            for offset in offsets:
                sock = socket.socket()
                sockets.append(sock)
                sock.bind(('127.0.0.1', base + offset))
            return base
        except OSError:
            pass
        finally:
            for sock in sockets:
                sock.close()
    raise RuntimeError('No se encontró un conjunto libre de puertos para GlassFish')


def claves_catalogo(pagina):
    return re.findall(r'<span[^>]*class="txtClave"[^>]*>([^<]+)</span>', pagina)


class Forms(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.forms = []
        self.resources = []
        self.ids = []
        self.current = None
        self.textarea = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get('id'):
            self.ids.append(attrs['id'])
        if tag == 'img' and attrs.get('src'):
            self.resources.append(attrs['src'])
        if tag == 'link' and attrs.get('rel') == 'stylesheet' and attrs.get('href'):
            self.resources.append(attrs['href'])
        if tag == 'form':
            self.current = {'attrs': attrs, 'inputs': [], 'links': [], 'textareas': []}
            self.forms.append(self.current)
        elif self.current and tag == 'input':
            self.current['inputs'].append(attrs)
        elif self.current and tag == 'a':
            self.current['links'].append(attrs)
        elif self.current and tag == 'textarea':
            self.textarea = {'attrs': attrs, 'value': ''}
            self.current['textareas'].append(self.textarea)

    def handle_data(self, data):
        if self.textarea is not None:
            self.textarea['value'] += data

    def handle_endtag(self, tag):
        if tag == 'textarea':
            self.textarea = None
        if tag == 'form':
            self.current = None


class Browser:
    def __init__(self, base):
        self.base = base
        self.cookies = CookieJar()
        self.opener = build_opener(HTTPCookieProcessor(self.cookies))

    def request(self, path, fields=None, allow_error=False):
        if path.startswith('/faces/'):
            path = path.lstrip('/')
        url = urljoin(self.base, path)
        data = None if fields is None else urlencode(fields).encode()
        try:
            response = self.opener.open(Request(url, data=data), timeout=10)
        except HTTPError as error:
            if not allow_error:
                raise
            response = error
        with response:
            return response.status, response.read().decode('utf-8', errors='replace')

    def login(self, name, password):
        _, html = self.request('/faces/login.xhtml')
        forms = Forms(html).forms
        matches = [form for form in forms if any(x.get('name', '').endswith(':txtCve') for x in form['inputs'])]
        if len(matches) != 1:
            raise AssertionError('No se encontró el formulario de login')
        form = matches[0]
        fields = {x['name']: x.get('value', '') for x in form['inputs'] if x.get('name') and x.get('type') == 'hidden'}
        for element in form['inputs']:
            key = element.get('name', '')
            if key.endswith(':txtCve'):
                fields[key] = name
            elif key.endswith(':txtPwd'):
                fields[key] = password
            elif element.get('type') == 'submit' and element.get('value') == 'Login':
                fields[key] = 'Login'
        return self.request(form['attrs']['action'], fields, allow_error=True)

    def logout(self):
        _, html = self.request('/faces/index.xhtml')
        for form in Forms(html).forms:
            for link in form['links']:
                match = re.search(r"(?:jsfcljs|cljs)\([^,]+,\{'([^']+)':'[^']+'\}", link.get('onclick', ''))
                if match:
                    fields = {x['name']: x.get('value', '') for x in form['inputs'] if x.get('name') and x.get('type') == 'hidden'}
                    fields[match.group(1)] = match.group(1)
                    return self.request(form['attrs']['action'], fields)
        raise AssertionError('No se encontró el enlace de logout')

    def catalogo_accion(self, pagina, accion, nombre=None, marca=None, categoria=None):
        formulario = next(f for f in Forms(pagina).forms if f['attrs'].get('id') == 'filtros')
        campos = {x['name']: x.get('value', '') for x in formulario['inputs']
                  if x.get('name') and x.get('type') in ('hidden', 'text')}
        for campo, valor in (('nombre', nombre), ('marca', marca), ('categoria', categoria)):
            if valor is not None:
                campos['filtros:' + campo] = valor
        boton = next(x for x in formulario['inputs'] if x.get('name') == 'filtros:' + accion)
        assert 'disabled' not in boton, f'Botón {accion} deshabilitado'
        campos[boton['name']] = boton.get('value', '')
        return self.request(formulario['attrs']['action'], campos)

    def seleccionar(self, nombre, accion='Modificar', view='consultarCatalogo.xhtml'):
        _, page = self.request('/faces/' + view)
        if any(form['attrs'].get('id') == 'filtros' for form in Forms(page).forms):
            _, page = self.catalogo_accion(page, 'buscar', nombre=nombre, marca='', categoria='')
        form = next(form for form in Forms(page).forms
                    if any(x.get('type') == 'submit' and x.get('value') == accion for x in form['inputs']))
        row = page.split(nombre, 1)[1]
        match = re.search(r'<input[^>]*name="([^"]+)"[^>]*value="' + re.escape(accion) + r'"', row)
        assert match, f'No se encontró el botón {accion} para {nombre}'
        fields = {x['name']: x.get('value', '') for x in form['inputs'] if x.get('name') and x.get('type') == 'hidden'}
        fields[match.group(1)] = accion
        return self.request(form['attrs']['action'], fields)


def main():
    if not __debug__:
        raise RuntimeError('Ejecute Python sin -O para conservar las comprobaciones')
    asadmin = Path(GLASSFISH_HOME) / 'bin/asadmin' if GLASSFISH_HOME else None
    if not WAR.is_file() or not JAVA.is_file() or (not asadmin and not JAR.is_file()):
        raise RuntimeError('Se requiere el WAR compilado, un JDK y GlassFish; consulte el README')
    if asadmin and not asadmin.is_file():
        raise RuntimeError('GLASSFISH_HOME debe apuntar al directorio que contiene bin/asadmin')
    env = {key: value for key, value in os.environ.items() if not key.startswith('PG')}
    env['JAVA_HOME'] = str(JAVA.parent.parent)
    env['PATH'] = str(JAVA.parent) + os.pathsep + env.get('PATH', '')
    version_servidor = run([asadmin, 'version', '--local'], env) if asadmin else 'Eclipse GlassFish 7.1.1 Embedded'
    if 'Eclipse GlassFish 7.1.1' in version_servidor:
        version_requerida = '17'
    elif asadmin and 'Eclipse GlassFish 8.0.5' in version_servidor:
        version_requerida = '21'
    else:
        raise RuntimeError('Se requiere GlassFish completo 7.1.1 o 8.0.5, o Embedded 7.1.1')
    java_version = subprocess.run([str(JAVA), '-version'], text=True, capture_output=True, env=env, timeout=15)
    if java_version.returncode or not re.search(r'version "' + version_requerida + r'(?:\.|\")',
                                               java_version.stderr + java_version.stdout):
        raise RuntimeError(f'La combinación seleccionada requiere JAVA_HOME apuntando a un JDK {version_requerida}')
    print(next(linea.strip() for linea in version_servidor.splitlines() if 'Eclipse GlassFish' in linea))
    print((java_version.stderr + java_version.stdout).splitlines()[0])
    bindir = Path(run(['pg_config', '--bindir'], env).strip())
    if not re.search(r'\b16\.', run([bindir / 'initdb', '--version'], env)):
        raise RuntimeError('Se requiere PostgreSQL 16')
    admin = getpass.getuser()
    with tempfile.TemporaryDirectory(prefix='oscar-cdi-test-') as directory:
        root = Path(directory)
        data = root / 'postgres'
        sock = root / 'socket'
        sock.mkdir(mode=0o700)
        pg_port, http_port = unused_port(), unused_port()
        if pg_port == http_port:
            raise RuntimeError('Los puertos elegidos coinciden; vuelva a ejecutar la prueba')
        run([bindir/'initdb', '-D', data, '--no-locale', '--encoding=UTF8',
             '--auth-local=trust', '--auth-host=trust'], env)
        options = f"-k {shlex.quote(str(sock))} -p {pg_port} -c listen_addresses=127.0.0.1 -c unix_socket_permissions=0700"
        run([bindir/'pg_ctl', '-D', data, '-l', root/'postgres.log', '-o', options, '-w', 'start'], env)
        server = None
        dominio_activo = False
        dominio_intentado = False
        domains = root / 'domains'
        postgres_activo = True
        try:
            psql = [bindir/'psql', '-X', '-h', sock, '-p', pg_port, '-U', admin, '-v', 'ON_ERROR_STOP=1']
            run([*psql, '-d', 'postgres'], env,
                'CREATE ROLE tiendasw_pruebas_app LOGIN;\nCREATE DATABASE tiendasw_pruebas ENCODING \'UTF8\' TEMPLATE template0;\n')
            for filename in ('01_esquema.sql', '02_datos.sql', '03_permisos.sql', '04_verificacion.sql'):
                run([*psql, '-d', 'tiendasw_pruebas', '-f', ROOT/'script/pruebas'/filename], env)
            run([*psql, '-d', 'tiendasw_pruebas', '-c',
                 "UPDATE articulo SET fechasalida = DATE '2020-12-31' WHERE clave = 'SW00001'"], env)
            if asadmin:
                portbase = puerto_base_libre({pg_port})
                http_port, admin_port = portbase + 80, portbase + 48
                domains.mkdir(mode=0o700)
                run([asadmin, 'create-domain', '--nopassword=true', '--domaindir', domains,
                     '--portbase', str(portbase), 'pruebas'], env)
                domain_path = domains/'pruebas/config/domain.xml'
                domain = domain_path.read_text(encoding='utf-8').replace('address="0.0.0.0"', 'address="127.0.0.1"')
                domain = re.sub(r'(<network-listener\s+)(?![^>]*\baddress=)',
                                r'\1address="127.0.0.1" ', domain)
                # create-domain no incluye jms-service en server-config; GlassFish lo
                # generaría en el arranque y el broker escucharía en toda la red.
                marca_config = '<config name="server-config">'
                if domain.count(marca_config) != 1:
                    raise RuntimeError('No se encontró server-config en el dominio temporal')
                jms_local = ('<jms-service type="EMBEDDED" default-jms-host="default_JMS_host">'
                             '<jms-host name="default_JMS_host" host="127.0.0.1" port="${JMS_PROVIDER_PORT}"/>'
                             '<property name="imq.hostname" value="127.0.0.1"/>'
                             '</jms-service>')
                domain = domain.replace(marca_config, marca_config + jms_local, 1)
                domain_path.write_text(domain, encoding='utf-8')
            else:
                with ZipFile(JAR) as archive:
                    domain = archive.read('org/glassfish/embed/domain.xml').decode('utf-8')
                old = '<network-listener port="0" protocol="http-listener" transport="tcp" name="http-listener" thread-pool="http-thread-pool" enabled="false" />'
                new = f'<network-listener address="127.0.0.1" port="{http_port}" protocol="http-listener" transport="tcp" name="http-listener" thread-pool="http-thread-pool" enabled="true" />'
                if domain.count(old) != 1:
                    raise RuntimeError('No coincide la configuración esperada de GlassFish 7.1.1')
                (root/'domain.xml').write_text(domain.replace(old, new), encoding='utf-8')
            shutil.copyfile(WAR, root/'app.war')
            with (root/'app.war').open('rb') as archivo:
                print('WAR preparado para despliegue, SHA-256:', hashlib.sha256(archivo.read()).hexdigest())
            env.update(TIENDASW_DB_URL=f'jdbc:postgresql://127.0.0.1:{pg_port}/tiendasw_pruebas',
                       TIENDASW_DB_USER='tiendasw_pruebas_app', TIENDASW_DB_PASSWORD='SoloPrueba123',
                       TIENDASW_PRUEBA_DESECHABLE='1')
            # El probe se ejecuta exclusivamente después de crear esta base temporal.
            with ZipFile(WAR) as archive:
                drivers = [name for name in archive.namelist()
                           if re.fullmatch(r'WEB-INF/lib/postgresql-[^/]+\.jar', name)]
                if len(drivers) != 1:
                    raise RuntimeError('El WAR debe incluir exactamente un controlador PostgreSQL')
                jdbc_jar = root/'postgresql.jar'
                jdbc_jar.write_bytes(archive.read(drivers[0]))
            classpath = os.pathsep.join(str(path) for path in (
                ROOT/'compilacion-maven/target/test-classes', ROOT/'compilacion-maven/target/classes', jdbc_jar))
            print(run([JAVA, '-cp', classpath, 'modelo.JdbcAisladoProbe'], env).strip())
            print(run([JAVA, '-cp', classpath, 'modelo.CatalogoAisladoProbe'], env).strip())
            conexiones = run([*psql, '-d', 'tiendasw_pruebas', '-At', '-c',
                "SELECT count(*) FROM pg_stat_activity WHERE usename = 'tiendasw_pruebas_app'"], env).strip()
            assert conexiones == '0', f'Quedaron conexiones JDBC abiertas: {conexiones}'
            with (root/'glassfish.log').open('w') as log:
                if asadmin:
                    # Dominio sin contraseña solo para esta prueba temporal, con listeners en loopback.
                    dominio_intentado = True
                    run([asadmin, 'start-domain', '--domaindir', domains, 'pruebas'], env)
                    dominio_activo = True
                    run([asadmin, '--host', '127.0.0.1', '--port', str(admin_port),
                         'deploy', '--contextroot', '/proyecto', root/'app.war'], env)
                else:
                    server = subprocess.Popen([str(JAVA), '-jar', str(JAR), f'--httpPort={http_port}',
                                               f'--domainConfigFile={root}/domain.xml',
                                               f'deploy --contextroot=/proyecto {root}/app.war'],
                                              cwd=root, env=env, stdin=subprocess.PIPE, stdout=log, stderr=subprocess.STDOUT)
                base = f'http://127.0.0.1:{http_port}/proyecto/'
                visitante = Browser(base)
                for _ in range(60):
                    if server is not None and server.poll() is not None:
                        raise RuntimeError('GlassFish terminó durante el arranque')
                    try:
                        _, page = visitante.request('/faces/login.xhtml')
                        break
                    except (URLError, TimeoutError):
                        time.sleep(1)
                else:
                    raise RuntimeError('GlassFish no estuvo disponible en 60 segundos')
                assert 'txtCve' in page, 'No se renderizó el login'
                # La primera consulta después del despliegue debe cargar el controlador
                # y devolver datos, sin necesitar otra petición para inicializarlo.
                status, primer_catalogo = visitante.request('/faces/consultarCatalogo.xhtml')
                assert status == 200 and 'SW00001' in primer_catalogo and 'SW00012' in primer_catalogo, \
                    'No cargó el catálogo en la primera petición'
                status, page = visitante.request('')
                assert status == 200 and 'SOFT W' in page, 'No se resolvió la página de bienvenida'
                if os.environ.get('OSCAR_PAUSA_INICIAL') == '1':
                    if not sys.stdin.isatty():
                        raise RuntimeError('OSCAR_PAUSA_INICIAL requiere una terminal interactiva')
                    print(f'URL inicial de la versión migrada: {base}', flush=True)
                    input('Presiona Enter para ejecutar la regresión y cerrar el entorno... ')
                _, page = visitante.request('/faces/index.xhtml')
                assert 'SOFT W' in page and 'Consultar catálogo' in page, 'No se renderizó la plantilla inicial'
                for resource in Forms(page).resources:
                    assert '/faces/images/' not in resource and '/faces/estilos/' not in resource, f'Ruta relativa incorrecta: {resource}'
                    visitante.opener.open(urljoin(base, resource), timeout=10).close()
                for view in ('registrarCliente.xhtml', 'consultarCatalogo_1.xhtml', 'consultarCatalogo_2.xhtml'):
                    status, _ = visitante.request('/faces/' + view)
                    assert status == 200, f'No se pudo mostrar {view}: HTTP {status}'
                _, page = visitante.request('/faces/consultarCatalogo.xhtml')
                assert 'SW00001' in page and 'SW00013' not in page, 'No se renderizó el catálogo público'
                assert 'Modificar' not in page and 'Eliminar' not in page and 'Agregar' not in page, 'Visitante vio acciones administrativas'
                assert '2020-12-31' in page, 'La fecha de fin de año no se mostró correctamente'
                pictures = [resource for resource in Forms(page).resources if '/imagenes/' in resource]
                assert len(pictures) == 10, 'La primera página debe tener 10 imágenes de productos'
                for resource in set(pictures):
                    assert '/faces/imagenes/' not in resource, f'Ruta de imagen incorrecta: {resource}'
                    visitante.opener.open(urljoin(base, resource), timeout=10).close()
                # Páginas y filtros se ejercitan con ViewState reales y sesiones separadas.
                claves_primera = claves_catalogo(page)
                assert len(claves_primera) == 10 and 'Página 1 de 2' in page, 'Primera página incorrecta'
                status, segunda = visitante.catalogo_accion(page, 'siguiente')
                claves_segunda = claves_catalogo(segunda)
                assert status == 200 and 'Página 2 de 2' in segunda and len(claves_segunda) == 2
                assert not set(claves_primera) & set(claves_segunda), 'Una fila se repitió entre páginas'
                assert 'SW00013' not in segunda, 'Apareció un producto dado de baja'
                _, filtrada = visitante.catalogo_accion(segunda, 'buscar', nombre='Office')
                assert 'Página 1 de 1' in filtrada and 'SW00001' in filtrada and '1 producto' in filtrada
                _, combinada = visitante.catalogo_accion(filtrada, 'buscar', nombre='Hoja',
                                                           marca='DemoSoft', categoria='Ofimática')
                assert claves_catalogo(combinada) == ['SW00006'] and '1 producto' in combinada, 'Filtros combinados incorrectos'
                _, vacia = visitante.catalogo_accion(combinada, 'buscar', nombre='sin-coincidencias')
                assert 'No se encontraron productos con esos filtros.' in vacia and '0 productos' in vacia
                _, limpia = visitante.catalogo_accion(vacia, 'limpiar')
                assert 'Página 1 de 2' in limpia and len(claves_catalogo(limpia)) == 10
                # Alterar filtros desde la segunda página y pulsar Anterior también vuelve a la primera.
                _, segunda = visitante.catalogo_accion(limpia, 'siguiente')
                _, cambio = visitante.catalogo_accion(segunda, 'anterior', nombre='Office')
                assert 'Página 1 de 1' in cambio and 'SW00001' in cambio
                otra_sesion = Browser(base)
                _, otra = otra_sesion.request('/faces/consultarCatalogo.xhtml')
                _, otra = otra_sesion.catalogo_accion(otra, 'buscar', marca='DevDemo')
                assert 'SW00009' in claves_catalogo(otra) and 'SW00001' not in claves_catalogo(otra)
                _, propia = visitante.catalogo_accion(cambio, 'buscar', nombre='Office')
                assert 'SW00001' in claves_catalogo(propia) and 'SW00009' not in claves_catalogo(propia)
                _, otra = otra_sesion.catalogo_accion(otra, 'buscar', marca='DevDemo')
                assert 'SW00009' in claves_catalogo(otra) and 'SW00001' not in claves_catalogo(otra), 'Los filtros cruzaron sesiones'
                _, pestana1 = visitante.request('/faces/consultarCatalogo.xhtml')
                _, pestana2 = visitante.request('/faces/consultarCatalogo.xhtml')
                _, pestana1 = visitante.catalogo_accion(pestana1, 'buscar', nombre='Office')
                _, pestana2 = visitante.catalogo_accion(pestana2, 'buscar', marca='DevDemo')
                _, pestana1 = visitante.catalogo_accion(pestana1, 'buscar')
                assert claves_catalogo(pestana1) == ['SW00001'], 'Los filtros cruzaron vistas de una sesión'
                run([*psql, '-d', 'tiendasw_pruebas', '-c',
                     "INSERT INTO articulo SELECT 'PG90000', 'Edición d''Óscar', 'Marca Ágil', "
                     "fechasalida, 'Prueba', precio, existencia, requisitosHW, requisitosSW, "
                     "descripcion, imagen, 0 FROM articulo WHERE clave='SW00001'"], env)
                _, especial = otra_sesion.catalogo_accion(otra, 'buscar', nombre="d'Óscar",
                                                            marca='Ágil', categoria='Prueba')
                assert 'PG90000' in especial and '1 producto' in especial, 'Falló filtro con acentos y apóstrofo'
                run([*psql, '-d', 'tiendasw_pruebas', '-c', "DELETE FROM articulo WHERE clave='PG90000'"], env)
                print('OK: filtros, limpieza, paginación, sesiones y caracteres especiales por HTTP.')
                # La URL directa se protege aun cuando no exista una sesión previa.
                sin_sesion = Browser(base)
                for path in ('/faces/articuloEdicion.xhtml', 'articuloEdicion.xhtml'):
                    status, _ = sin_sesion.request(path, allow_error=True)
                    assert status == 403, f'Visitante accedió directamente a {path}: HTTP {status}'
                    status, _ = sin_sesion.request(path, {'operacion': 'eliminar'}, allow_error=True)
                    assert status == 403, f'Visitante envió un formulario a {path}: HTTP {status}'
                for path in ('/faces/%61rticuloEdicion.xhtml', '/faces/articuloEdicion.xhtml;prueba=1'):
                    status, _ = sin_sesion.request(path, allow_error=True)
                    assert status in (403, 404), f'Una variante de URL evadió el control: {path}, HTTP {status}'
                administrador, cliente = Browser(base), Browser(base)
                status, page = administrador.login('adminprueba', 'Prueba123')
                assert status == 200 and 'adminprueba' in page, f'Falló login de administrador: HTTP {status}'
                status, page = cliente.login('cliente01', 'Prueba123')
                assert status == 200 and 'cliente01' in page, f'Falló login de cliente: HTTP {status}'
                for browser in (visitante, cliente):
                    for path in ('/faces/articuloEdicion.xhtml', 'articuloEdicion.xhtml'):
                        status, _ = browser.request(path, allow_error=True)
                        assert status == 403, f'Usuario sin permisos accedió a {path}: HTTP {status}'
                        status, _ = browser.request(path, {'operacion': 'modificar'}, allow_error=True)
                        assert status == 403, f'Usuario sin permisos envió datos a {path}: HTTP {status}'
                _, page = cliente.request('/faces/consultarCatalogo.xhtml')
                ids = Forms(page).ids
                checks = [item for item in ids if item.endswith(':checkbox')]
                amounts = [item for item in ids if item.endswith(':nCantidad')]
                assert len(checks) == 10 and len(set(checks)) == 10, 'Casillas de cliente ausentes o con identificadores duplicados'
                assert len(amounts) == 10 and len(set(amounts)) == 10, 'Cantidades de cliente ausentes o con identificadores duplicados'
                assert 'Modificar' not in page and 'Eliminar' not in page, 'Cliente vio acciones administrativas'
                assert page.count('El producto aún no sale a la venta') == 1, 'Aviso de fecha futura incorrecto'
                _, page = cliente.request('/faces/consultarCatalogo_2.xhtml')
                checks = [item for item in Forms(page).ids if item.endswith(':checkbox')]
                assert len(checks) == 12 and len(set(checks)) == 12, 'Casillas duplicadas en la variante de catálogo'
                for browser, own, other in ((administrador, 'adminprueba', 'cliente01'), (cliente, 'cliente01', 'adminprueba')):
                    _, page = browser.request('/faces/index.xhtml')
                    assert own in page and other not in page and 'Logout' in page, 'Sesiones mezcladas'
                    _, page = browser.request('/faces/login.xhtml')
                    assert own in page and other not in page, 'Sesión no conservada al navegar'
                _, page = visitante.request('/faces/index.xhtml')
                assert 'adminprueba' not in page and 'cliente01' not in page and 'Logout' not in page
                status, page = visitante.login('adminprueba', 'Prueba124')
                assert status == 200 and 'Usuario o contraseña incorrectos' in page, 'No se informó el login incorrecto'
                status, page = visitante.login('ab', 'Prueba123')
                assert status == 200 and 'mensajes' in page, 'No se mostró la validación del usuario'
                status, page = visitante.login('adminprueba', 'abc')
                assert status == 200 and 'mensajes' in page, 'No se mostró la validación de contraseña'
                _, page = visitante.request('/faces/index.xhtml')
                assert 'adminprueba' not in page and 'Logout' not in page, 'Un login incorrecto inició sesión'
                _, page = administrador.request('/faces/consultarCatalogo.xhtml')
                assert 'SW00001' in page and 'Agregar' in page, 'No se resolvió el catálogo del administrador'
                forms = [form for form in Forms(page).forms if form['attrs'].get('id') == 'articulos']
                assert len(forms) == 1, 'No se encontró el formulario del catálogo'
                form = forms[0]
                fields = {x['name']: x.get('value', '') for x in form['inputs'] if x.get('name') and x.get('type') == 'hidden'}
                # Enviar nombres de botones administrativos con el ViewState propio
                # del visitante o cliente no debe ejecutar ninguna de las operaciones.
                botones_admin = {action: next(x for x in form['inputs']
                                  if x.get('type') == 'submit' and x.get('value') == action)
                                 for action in ('Agregar', 'Modificar', 'Eliminar')}
                consulta_estado = "SELECT md5(string_agg(row_to_json(articulo)::text, ',' ORDER BY clave)) FROM articulo"
                estado_antes = run([*psql, '-d', 'tiendasw_pruebas', '-At', '-c', consulta_estado], env).strip()
                for browser in (visitante, cliente):
                    for action, button in botones_admin.items():
                        status, catalogo = browser.request('/faces/consultarCatalogo.xhtml')
                        assert status == 200 and 'SW00001' in catalogo, 'El catálogo dejó de ser público'
                        formulario = next(f for f in Forms(catalogo).forms if f['attrs'].get('id') == 'articulos')
                        falsificados = {x['name']: x.get('value', '') for x in formulario['inputs']
                                        if x.get('name') and x.get('type') == 'hidden'}
                        falsificados[button['name']] = action
                        status, _ = browser.request(formulario['attrs']['action'], falsificados, allow_error=True)
                        assert status in (200, 403), f'Error inesperado en formulario falsificado: HTTP {status}'
                estado_despues = run([*psql, '-d', 'tiendasw_pruebas', '-At', '-c', consulta_estado], env).strip()
                assert estado_antes == estado_despues, 'Un formulario falsificado modificó artículos'
                buttons = [x for x in form['inputs'] if x.get('type') == 'submit' and x.get('value') == 'Agregar']
                assert len(buttons) == 1, 'No se encontró la acción de agregar'
                fields[buttons[0]['name']] = buttons[0]['value']
                status, page = administrador.request(form['attrs']['action'], fields)
                assert status == 200 and 'insertar' in page and 'txtClave' in page, 'No se conservó el estado de edición CDI'
                _, page = administrador.request('/faces/articuloEdicion.xhtml')
                assert 'insertar' in page and 'txtClave' in page, 'El estado de edición no persistió entre peticiones'
                status, page = administrador.seleccionar('Windows 7 Ultimate', view='consultarCatalogo_2.xhtml')
                assert status == 200 and 'SW00002' in page, 'La variante no abrió el artículo seleccionado'
                status, page = administrador.seleccionar('Office 2010')
                assert status == 200 and 'modificar' in page and '2020-12-31' in page, 'No se abrió la edición con la fecha correcta'
                _, page = administrador.request('/faces/articuloEdicion.xhtml')
                assert '2020-12-31' in page and 'SW00001' in page, 'El artículo seleccionado no se conservó'
                status, page = administrador.seleccionar('Windows 7 Ultimate')
                assert status == 200 and 'SW00002' in page, 'Al cambiar de artículo se mantuvo el anterior'
                _, page = administrador.request('/faces/consultarCatalogo.xhtml')
                form = next(form for form in Forms(page).forms if form['attrs'].get('id') == 'articulos')
                fields = {x['name']: x.get('value', '') for x in form['inputs'] if x.get('name') and x.get('type') == 'hidden'}
                add = next(x for x in form['inputs'] if x.get('type') == 'submit' and x.get('value') == 'Agregar')
                fields[add['name']] = 'Agregar'
                _, page = administrador.request(form['attrs']['action'], fields)
                add_form = next(form for form in Forms(page).forms
                                if any(x.get('name', '').endswith(':txtClave') for x in form['inputs']))
                new_key = next(x for x in add_form['inputs'] if x.get('name', '').endswith(':txtClave'))
                assert new_key.get('value', '') == '', 'El formulario de alta conserva el artículo anterior'
                # El administrador sí puede completar el alta mediante el formulario real.
                alta = {x['name']: x.get('value', '') for x in add_form['inputs']
                        if x.get('name') and 'disabled' not in x and x.get('type') in ('hidden', 'text')}
                alta.update({x['attrs']['name']: x['value'] for x in add_form['textareas']
                             if x['attrs'].get('name') and 'disabled' not in x['attrs']})
                valores = {'txtClave': 'SW00998', 'txtNombre': 'Producto seguro', 'txtMarca': 'Marca',
                           'txtCategoria': 'Software', 'txtPrecio': '99', 'txtExistencia': '3',
                           'txtFecha': '2020-12-31', 'txtRequisitosHW': 'Memoria',
                           'txtRequisitosSW': 'Sistema', 'txtDescripcion': 'Prueba aislada'}
                for sufijo, valor in valores.items():
                    alta[next(key for key in alta if key.endswith(':' + sufijo))] = valor
                enviar = next(x for x in add_form['inputs'] if x.get('type') == 'submit' and x.get('value') == 'Agregar')
                alta[enviar['name']] = enviar['value']
                # Incluso un formulario y ViewState reales del administrador se rechazan
                # al enviarlos en las sesiones del visitante y del cliente.
                for browser in (visitante, cliente):
                    status, _ = browser.request(add_form['attrs']['action'], alta, allow_error=True)
                    assert status == 403, f'Formulario administrativo aceptado por otra sesión: HTTP {status}'
                assert run([*psql, '-d', 'tiendasw_pruebas', '-At', '-c',
                            "SELECT count(*) FROM articulo WHERE clave='SW00998'"], env).strip() == '0'
                status, page = administrador.request(add_form['attrs']['action'], alta)
                assert status == 200 and 'Producto seguro' in page, 'El administrador no pudo registrar el producto'
                assert run([*psql, '-d', 'tiendasw_pruebas', '-At', '-c',
                            "SELECT count(*) FROM articulo WHERE clave='SW00998' AND bajalogica=0"], env).strip() == '1'
                status, page = administrador.seleccionar('Office 2010')
                assert status == 200 and 'SW00001' in page, 'No se volvió a cargar el artículo seleccionado'
                edit_form = next(form for form in Forms(page).forms
                                 if any(x.get('name', '').endswith(':txtNombre') for x in form['inputs']))
                fields = {x['name']: x.get('value', '') for x in edit_form['inputs']
                          if x.get('name') and 'disabled' not in x and x.get('type') in ('hidden', 'text')}
                fields.update({x['attrs']['name']: x['value'] for x in edit_form['textareas']
                               if x['attrs'].get('name') and 'disabled' not in x['attrs']})
                nombre = next(key for key in fields if key.endswith(':txtNombre'))
                fields[nombre] = 'Office 2010 Prueba'
                submit = next(x for x in edit_form['inputs'] if x.get('type') == 'submit' and x.get('value') == 'Modificar')
                fields[submit['name']] = submit['value']
                fecha_field = next(key for key in fields if key.endswith(':txtFecha'))
                invalid = {**fields, fecha_field: '2020-02-30'}
                status, error_page = administrador.request(edit_form['attrs']['action'], invalid)
                assert status == 200 and 'mensajes' in error_page and 'txtFecha' in error_page, 'No se mostró el error de fecha inválida'
                fecha_anterior = run([*psql, '-d', 'tiendasw_pruebas', '-At', '-c',
                                      "SELECT fechasalida FROM articulo WHERE clave='SW00001'"], env).strip()
                assert fecha_anterior == '2020-12-31', 'La fecha inválida modificó la base'
                print('OK: fecha inválida rechazada sin modificar la base.')
                _, page = administrador.request('/faces/articuloEdicion.xhtml')
                edit_form = next(form for form in Forms(page).forms
                                 if any(x.get('name', '').endswith(':txtNombre') for x in form['inputs']))
                fields = {x['name']: x.get('value', '') for x in edit_form['inputs']
                          if x.get('name') and 'disabled' not in x and x.get('type') in ('hidden', 'text')}
                fields.update({x['attrs']['name']: x['value'] for x in edit_form['textareas']
                               if x['attrs'].get('name') and 'disabled' not in x['attrs']})
                fields[next(key for key in fields if key.endswith(':txtNombre'))] = 'Office 2010 Prueba'
                submit = next(x for x in edit_form['inputs'] if x.get('type') == 'submit' and x.get('value') == 'Modificar')
                fields[submit['name']] = submit['value']
                for browser in (visitante, cliente):
                    status, _ = browser.request(edit_form['attrs']['action'], fields, allow_error=True)
                    assert status == 403, f'Formulario de modificación aceptado por otra sesión: HTTP {status}'
                nombre_anterior = run([*psql, '-d', 'tiendasw_pruebas', '-At', '-c',
                                       "SELECT nombre FROM articulo WHERE clave='SW00001'"], env).strip()
                assert nombre_anterior == 'Office 2010', 'Una sesión sin permiso modificó el producto'
                status, page = administrador.request(edit_form['attrs']['action'], fields)
                assert status == 200 and 'id="articulos"' in page and 'Office 2010 Prueba' in page, 'No se completó la modificación del artículo'
                dato = run([*psql, '-d', 'tiendasw_pruebas', '-At', '-c',
                            "SELECT fechasalida || '|' || nombre FROM articulo WHERE clave = 'SW00001'"], env).strip()
                assert dato == '2020-12-31|Office 2010 Prueba', f'El artículo guardado no coincide: {dato}'
                # Fechas de comparación: normal, cambio de año y año bisiesto.
                # Se vuelve a guardar el 31 de diciembre para la prueba de baja.
                for fecha in ('2019-06-15', '2020-12-31', '2021-01-01', '2020-02-29', '2020-12-31'):
                    status, page = administrador.seleccionar('Office 2010 Prueba')
                    assert status == 200, f'No se abrió la edición para {fecha}'
                    formulario = next(form for form in Forms(page).forms
                                      if any(x.get('name', '').endswith(':txtFecha') for x in form['inputs']))
                    valores_fecha = {x['name']: x.get('value', '') for x in formulario['inputs']
                                     if x.get('name') and 'disabled' not in x and x.get('type') in ('hidden', 'text')}
                    valores_fecha.update({x['attrs']['name']: x['value'] for x in formulario['textareas']
                                          if x['attrs'].get('name') and 'disabled' not in x['attrs']})
                    valores_fecha[next(key for key in valores_fecha if key.endswith(':txtFecha'))] = fecha
                    boton = next(x for x in formulario['inputs']
                                 if x.get('type') == 'submit' and x.get('value') == 'Modificar')
                    valores_fecha[boton['name']] = boton['value']
                    status, pagina_guardada = administrador.request(formulario['attrs']['action'], valores_fecha)
                    assert status == 200 and 'Office 2010 Prueba' in pagina_guardada, f'Falló guardar {fecha}'
                    almacenada = run([*psql, '-d', 'tiendasw_pruebas', '-At', '-c',
                                      "SELECT fechasalida FROM articulo WHERE clave = 'SW00001'"], env).strip()
                    assert almacenada == fecha, f'Fecha escrita {fecha}, almacenada {almacenada}'
                    status, pagina_edicion = administrador.seleccionar('Office 2010 Prueba')
                    assert status == 200 and fecha in pagina_edicion, f'Fecha {fecha} no se volvió a mostrar'
                    print(f'Fecha migrada: escrita={fecha}, almacenada={almacenada}, mostrada={fecha}')
                status, page = administrador.seleccionar('Office 2010 Prueba', accion='Eliminar')
                assert status == 200 and 'eliminar' in page and '2020-12-31' in page, 'No se abrió la confirmación de baja'
                delete_form = next(form for form in Forms(page).forms
                                   if any(x.get('type') == 'submit' and x.get('value') == 'Eliminar' for x in form['inputs']))
                fields = {x['name']: x.get('value', '') for x in delete_form['inputs'] if x.get('name') and x.get('type') == 'hidden'}
                submit = next(x for x in delete_form['inputs'] if x.get('type') == 'submit' and x.get('value') == 'Eliminar')
                fields[submit['name']] = 'Eliminar'
                for browser in (visitante, cliente):
                    status, _ = browser.request(delete_form['attrs']['action'], fields, allow_error=True)
                    assert status == 403, f'Formulario de baja aceptado por otra sesión: HTTP {status}'
                assert run([*psql, '-d', 'tiendasw_pruebas', '-At', '-c',
                            "SELECT bajalogica FROM articulo WHERE clave='SW00001'"], env).strip() == '0'
                status, page = administrador.request(delete_form['attrs']['action'], fields)
                assert status == 200 and 'id="articulos"' in page and 'Office 2010 Prueba' not in page, 'No volvió al catálogo tras la baja'
                baja = run([*psql, '-d', 'tiendasw_pruebas', '-At', '-c',
                            "SELECT bajalogica FROM articulo WHERE clave = 'SW00001'"], env).strip()
                assert baja == '1', 'La operación no registró una baja lógica'
                admin_session = next((cookie.value for cookie in administrador.cookies if cookie.name == 'JSESSIONID'), None)
                assert admin_session, 'No se encontró la cookie de sesión del administrador'
                status, _ = administrador.logout()
                assert status == 200, f'Falló logout: HTTP {status}'
                _, page = administrador.request('/faces/index.xhtml')
                assert 'adminprueba' not in page and 'Logout' not in page, 'La sesión no se cerró'
                status, _ = administrador.request('/faces/articuloEdicion.xhtml', allow_error=True)
                assert status == 403, 'El administrador conservó acceso tras cerrar sesión'
                status, _ = administrador.request(delete_form['attrs']['action'], fields, allow_error=True)
                assert status == 403, 'Un formulario anterior siguió autorizado después de cerrar sesión'
                replay_post = Request(urljoin(base, delete_form['attrs']['action']), data=urlencode(fields).encode(),
                                      headers={'Cookie': f'JSESSIONID={admin_session}'})
                try:
                    build_opener().open(replay_post, timeout=10).close()
                    raise AssertionError('Se aceptó un formulario con la cookie de sesión invalidada')
                except HTTPError as error:
                    assert error.code == 403, f'Cookie invalidada: HTTP {error.code}'
                baja_final = run([*psql, '-d', 'tiendasw_pruebas', '-At', '-c',
                                  "SELECT bajalogica FROM articulo WHERE clave = 'SW00001'"], env).strip()
                assert baja_final == '1', 'El formulario antiguo alteró los datos tras el logout'
                _, page = cliente.request('/faces/index.xhtml')
                assert 'cliente01' in page and 'Logout' in page, 'Cerrar una sesión afectó a la otra'
                replay = Request(urljoin(base, 'faces/index.xhtml'), headers={'Cookie': f'JSESSIONID={admin_session}'})
                with build_opener().open(replay, timeout=10) as response:
                    page = response.read().decode('utf-8', errors='replace')
                assert 'adminprueba' not in page and 'Logout' not in page, 'La cookie anterior siguió autenticada'
                status, _ = cliente.logout()
                assert status == 200, f'Falló logout del cliente: HTTP {status}'
                _, page = cliente.request('/faces/index.xhtml')
                assert 'cliente01' not in page and 'Logout' not in page, 'La sesión del cliente no se cerró'
                # Se revisa el registro antes del fallo de conexión provocado a propósito.
                ruta_log = domains/'pruebas/logs/server.log' if asadmin else root/'glassfish.log'
                contenido_log = ruta_log.read_text(encoding='utf-8', errors='replace')
                copia_log = os.environ.get('OSCAR_LOG_FILE')
                if copia_log:
                    Path(copia_log).write_text(contenido_log, encoding='utf-8')
                graves = [linea for linea in contenido_log.splitlines()
                          if re.search(r'(?i)\bSEVERE\b', linea)]
                advertencias = [linea for linea in contenido_log.splitlines()
                                if re.search(r'(?i)\bWARNING\b', linea)]
                print(f'Registro GlassFish antes de la caída deliberada: {len(graves)} líneas SEVERE, '
                      f'{len(advertencias)} WARNING.')
                # Embedded Web registra este error de instrumentación para su
                # listener HTTPS deshabilitado; no corresponde a la aplicación.
                conocido_embedded = 'Error adding HttpProbes. NetworkListener https-listeners GrizzlyProxy is NULL'
                inesperados = [linea for linea in graves if asadmin or conocido_embedded not in linea]
                if graves and not inesperados:
                    print('SEVERE conocido de Embedded Web: sonda HTTPS deshabilitada.')
                if inesperados:
                    raise AssertionError('Errores SEVERE inesperados; revise OSCAR_LOG_FILE')
                if os.environ.get('OSCAR_PAUSA_VISUAL') == '1':
                    if not sys.stdin.isatty():
                        raise RuntimeError('OSCAR_PAUSA_VISUAL requiere una terminal interactiva')
                    print(f'Abre {base} para revisar las pantallas temporales.')
                    print('Administrador ficticio: adminprueba / Prueba123; cliente: cliente01 / Prueba123.')
                    input('Presiona Enter para cerrar la aplicación y eliminar los datos de prueba... ')
                # Simular una caída solo del clúster temporal y verificar el mensaje de login.
                run([bindir/'pg_ctl', '-D', data, '-m', 'fast', '-w', 'stop'], env)
                postgres_activo = False
                status, page = visitante.login('adminprueba', 'Prueba123')
                assert status == 200 and 'No fue posible iniciar sesión' in page, 'No se informó el fallo de conexión'
                assert 'SoloPrueba123' not in page, 'La respuesta expuso la contraseña JDBC'
                print('OK: acceso por rol, formularios, catálogo, alta, edición, baja, logout y caída de PostgreSQL temporales.')
        finally:
            error_limpieza = None
            if dominio_intentado:
                try:
                    run([asadmin, 'stop-domain', '--domaindir', domains, 'pruebas'], env)
                except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
                    if dominio_activo:
                        error_limpieza = error
            if server is not None:
                server.terminate()
                try:
                    server.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    server.kill()
                    server.wait()
            if postgres_activo:
                run([bindir/'pg_ctl', '-D', data, '-m', 'fast', '-w', 'stop'], env)
            if error_limpieza:
                raise RuntimeError('No se pudo detener el dominio temporal') from error_limpieza


if __name__ == '__main__':
    try:
        main()
    except (AssertionError, OSError, RuntimeError, subprocess.TimeoutExpired, HTTPError) as error:
        print(f'Error de prueba: {error}', file=sys.stderr)
        sys.exit(1)
