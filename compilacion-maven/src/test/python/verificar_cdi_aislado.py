#!/usr/bin/env python3
"""Ejercita CDI con PostgreSQL 16 y GlassFish temporales, aislados en loopback."""

import getpass
from html.parser import HTMLParser
from http.cookiejar import CookieJar
import os
from pathlib import Path
import re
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


class Forms(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.forms = []
        self.current = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'form':
            self.current = {'attrs': attrs, 'inputs': [], 'links': []}
            self.forms.append(self.current)
        elif self.current and tag == 'input':
            self.current['inputs'].append(attrs)
        elif self.current and tag == 'a':
            self.current['links'].append(attrs)

    def handle_endtag(self, tag):
        if tag == 'form':
            self.current = None


class Browser:
    def __init__(self, base):
        self.base = base
        self.cookies = CookieJar()
        self.opener = build_opener(HTTPCookieProcessor(self.cookies))

    def request(self, path, fields=None, allow_error=False):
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


def main():
    if not __debug__:
        raise RuntimeError('Ejecute Python sin -O para conservar las comprobaciones')
    if not WAR.is_file() or not JAR.is_file() or not JAVA.is_file():
        raise RuntimeError('Se requiere el WAR compilado, JDK 17 y GlassFish Embedded Web 7.1.1; consulte el README')
    env = {key: value for key, value in os.environ.items() if not key.startswith('PG')}
    java_version = subprocess.run([str(JAVA), '-version'], text=True, capture_output=True, env=env, timeout=15)
    if java_version.returncode or not re.search(r'version "17(?:\.|\")', java_version.stderr + java_version.stdout):
        raise RuntimeError('La prueba requiere JAVA_HOME apuntando a un JDK 17')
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
        try:
            psql = [bindir/'psql', '-X', '-h', sock, '-p', pg_port, '-U', admin, '-v', 'ON_ERROR_STOP=1']
            run([*psql, '-d', 'postgres'], env,
                'CREATE ROLE tiendasw_pruebas_app LOGIN;\nCREATE DATABASE tiendasw_pruebas ENCODING \'UTF8\' TEMPLATE template0;\n')
            for filename in ('01_esquema.sql', '02_datos.sql', '03_permisos.sql', '04_verificacion.sql'):
                run([*psql, '-d', 'tiendasw_pruebas', '-f', ROOT/'script/pruebas'/filename], env)
            with ZipFile(JAR) as archive:
                domain = archive.read('org/glassfish/embed/domain.xml').decode('utf-8')
            old = '<network-listener port="0" protocol="http-listener" transport="tcp" name="http-listener" thread-pool="http-thread-pool" enabled="false" />'
            new = f'<network-listener address="127.0.0.1" port="{http_port}" protocol="http-listener" transport="tcp" name="http-listener" thread-pool="http-thread-pool" enabled="true" />'
            if domain.count(old) != 1:
                raise RuntimeError('No coincide la configuración esperada de GlassFish 7.1.1')
            (root/'domain.xml').write_text(domain.replace(old, new), encoding='utf-8')
            shutil.copyfile(WAR, root/'app.war')
            env.update(TIENDASW_DB_URL=f'jdbc:postgresql://127.0.0.1:{pg_port}/tiendasw_pruebas',
                       TIENDASW_DB_USER='tiendasw_pruebas_app', TIENDASW_DB_PASSWORD='SoloPrueba123')
            with (root/'glassfish.log').open('w') as log:
                server = subprocess.Popen([str(JAVA), '-jar', str(JAR), f'--httpPort={http_port}',
                                           f'--domainConfigFile={root}/domain.xml', str(root/'app.war')],
                                          cwd=root, env=env, stdin=subprocess.PIPE, stdout=log, stderr=subprocess.STDOUT)
                base = f'http://127.0.0.1:{http_port}/'
                visitante = Browser(base)
                for _ in range(60):
                    if server.poll() is not None:
                        raise RuntimeError('GlassFish terminó durante el arranque')
                    try:
                        _, page = visitante.request('/faces/login.xhtml')
                        break
                    except (URLError, TimeoutError):
                        time.sleep(1)
                else:
                    raise RuntimeError('GlassFish no estuvo disponible en 60 segundos')
                assert 'txtCve' in page, 'No se renderizó el login'
                administrador, cliente = Browser(base), Browser(base)
                status, page = administrador.login('adminprueba', 'Prueba123')
                assert status == 200 and 'adminprueba' in page, f'Falló login de administrador: HTTP {status}'
                status, page = cliente.login('cliente01', 'Prueba123')
                assert status == 200 and 'cliente01' in page, f'Falló login de cliente: HTTP {status}'
                for browser, own, other in ((administrador, 'adminprueba', 'cliente01'), (cliente, 'cliente01', 'adminprueba')):
                    _, page = browser.request('/faces/index.xhtml')
                    assert own in page and other not in page and 'Logout' in page, 'Sesiones mezcladas'
                    _, page = browser.request('/faces/login.xhtml')
                    assert own in page and other not in page, 'Sesión no conservada al navegar'
                _, page = visitante.request('/faces/index.xhtml')
                assert 'adminprueba' not in page and 'cliente01' not in page and 'Logout' not in page
                status, _ = visitante.login('adminprueba', 'Prueba124')
                assert status in (200, 404), f'Respuesta inesperada al login incorrecto: HTTP {status}'
                _, page = visitante.request('/faces/index.xhtml')
                assert 'adminprueba' not in page and 'Logout' not in page, 'Un login incorrecto inició sesión'
                _, page = administrador.request('/faces/consultarCatalogo.xhtml')
                assert 'SW00001' in page and 'Agregar' in page, 'No se resolvió el catálogo del administrador'
                forms = [form for form in Forms(page).forms if form['attrs'].get('id') == 'articulos']
                assert len(forms) == 1, 'No se encontró el formulario del catálogo'
                form = forms[0]
                fields = {x['name']: x.get('value', '') for x in form['inputs'] if x.get('name') and x.get('type') == 'hidden'}
                buttons = [x for x in form['inputs'] if x.get('type') == 'submit' and x.get('value') == 'Agregar']
                assert len(buttons) == 1, 'No se encontró la acción de agregar'
                fields[buttons[0]['name']] = buttons[0]['value']
                status, page = administrador.request(form['attrs']['action'], fields)
                assert status == 200 and 'insertar' in page and 'txtClave' in page, 'No se conservó el estado de edición CDI'
                _, page = administrador.request('/faces/articuloEdicion.xhtml')
                assert 'insertar' in page and 'txtClave' in page, 'El estado de edición no persistió entre peticiones'
                admin_session = next((cookie.value for cookie in administrador.cookies if cookie.name == 'JSESSIONID'), None)
                assert admin_session, 'No se encontró la cookie de sesión del administrador'
                status, _ = administrador.logout()
                assert status == 200, f'Falló logout: HTTP {status}'
                _, page = administrador.request('/faces/index.xhtml')
                assert 'adminprueba' not in page and 'Logout' not in page, 'La sesión no se cerró'
                _, page = cliente.request('/faces/index.xhtml')
                assert 'cliente01' in page and 'Logout' in page, 'Cerrar una sesión afectó a la otra'
                replay = Request(urljoin(base, '/faces/index.xhtml'), headers={'Cookie': f'JSESSIONID={admin_session}'})
                with build_opener().open(replay, timeout=10) as response:
                    page = response.read().decode('utf-8', errors='replace')
                assert 'adminprueba' not in page and 'Logout' not in page, 'La cookie anterior siguió autenticada'
                status, _ = cliente.logout()
                assert status == 200, f'Falló logout del cliente: HTTP {status}'
                _, page = cliente.request('/faces/index.xhtml')
                assert 'cliente01' not in page and 'Logout' not in page, 'La sesión del cliente no se cerró'
                print('OK: login válido e inválido, catálogo, edición, sesiones aisladas y logout en GlassFish 7.1.1 y PostgreSQL 16 temporales.')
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
    except (AssertionError, OSError, RuntimeError, subprocess.TimeoutExpired, HTTPError) as error:
        print(f'Error de prueba: {error}', file=sys.stderr)
        sys.exit(1)
