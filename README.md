# SOFT W-LEARN — catálogo de software

Aplicación web heredada de 2012, desarrollada con JavaServer Faces, plantillas Facelets y PostgreSQL. El proyecto se ha migrado a Jakarta Faces y CDI; Maven genera un archivo WAR compatible con Java 17. La guía utiliza una instalación local persistente y GlassFish como servidor.

El catálogo es público. Un administrador autenticado puede registrar, modificar y dar de baja lógicamente artículos; el acceso a esas operaciones se comprueba en el servidor. La extensión añadida permite filtrar por nombre, marca y categoría, combinar y limpiar filtros, y navegar páginas de hasta 10 artículos activos.

## 1. Requisitos y versiones comprobadas

Esta guía describe **Ubuntu 24.04 de 64 bits** con Bash. El arranque automatizado usa `bash`, `perl`, `sed`, `grep`, `setsid`, `pg_isready` y `asadmin`; no requiere Python. Windows, macOS y otras distribuciones necesitan adaptar las rutas y no se han verificado siguiendo estos pasos. Se requiere acceso a Internet para descargar GlassFish y las dependencias Maven.

| Componente | Versión utilizada o configuración |
| --- | --- |
| Compilación | OpenJDK **17.0.21.0.3**, Maven **3.8.7**, `--release 17` |
| Servidor principal | GlassFish **8.0.5** completo, OpenJDK **21.0.13.0.3** |
| Servidor alternativo comprobado anteriormente | GlassFish **7.1.1** completo, OpenJDK **17.0.21.0.3** |
| Base de datos | PostgreSQL **16.15**, base UTF-8 |
| API de compilación | Jakarta EE **10.0.0**, ámbito `provided` |
| Controlador JDBC | PostgreSQL JDBC **42.7.15**, incluido en el WAR |
| Pruebas | JUnit **5.11.4**, Mockito **5.15.2** |

Las versiones exactas son las utilizadas en las verificaciones, no una promesa de que los repositorios de Ubuntu aún ofrezcan esas mismas revisiones. El `pom.xml` fija las dependencias y los plugins. Para reproducir exactamente el entorno, instala las revisiones indicadas; si usas otras, vuelve a probar.

**Java 17 y GlassFish 7:** GlassFish 7.1.1 implementa Jakarta EE 10 y puede ejecutarse con JDK 17. El WAR se compila para Java 17.

**Java 21 y GlassFish 8:** GlassFish 8.0.5 implementa Jakarta EE 11 y [requiere JDK 21 o superior](https://glassfish.org/download_gf8.html). El WAR conserva `--release 17`, pero el proceso del servidor necesita Java 21. Compilar para 17 no convierte al servidor 8 en ejecutable con Java 17. El mismo WAR se probó anteriormente en las dos combinaciones; los pasos automatizados siguientes utilizan GlassFish 8.

## 2. Instalar las herramientas

En Ubuntu 24.04, desde una terminal, instala los paquetes disponibles en tus repositorios:

```bash
sudo apt update
sudo apt install openjdk-17-jdk openjdk-21-jdk maven postgresql-16 postgresql-client-16 curl unzip perl util-linux
```

Si tu distribución no ofrece PostgreSQL 16, consulta las [instrucciones oficiales de PostgreSQL para Ubuntu](https://www.postgresql.org/download/linux/ubuntu/). Confirma las versiones y rutas:

```bash
/usr/lib/jvm/java-17-openjdk-amd64/bin/java -version
/usr/lib/jvm/java-21-openjdk-amd64/bin/java -version
mvn -version
/usr/lib/postgresql/16/bin/postgres --version
psql --version
```

Las rutas `amd64` corresponden a Ubuntu x86-64; ajústalas si tu JDK está instalado en otro lugar. Selecciona Java 17 para compilar en la terminal actual:

```bash
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export PATH="$JAVA_HOME/bin:$PATH"
java -version
```

### Obtener GlassFish 8.0.5 completo

La instalación es independiente de cualquier GlassFish que ya tengas. Comprueba que no exista `~/.local/opt/glassfish-8.0.5` antes de descomprimir y no sobrescribas una instalación previa:

```bash
mkdir -p ~/.local/opt/glassfish-8.0.5
curl -fL -o /tmp/glassfish-8.0.5.zip \
  https://repo.maven.apache.org/maven2/org/glassfish/main/distributions/glassfish/8.0.5/glassfish-8.0.5.zip
printf '%s  %s\n' '19a948687603935766fbfdc24b7a67d0e6a7516dcde63cfab0b18891c45e1584' /tmp/glassfish-8.0.5.zip | sha256sum -c -
unzip -q /tmp/glassfish-8.0.5.zip -d ~/.local/opt/glassfish-8.0.5
test -x ~/.local/opt/glassfish-8.0.5/glassfish8/bin/asadmin && echo 'GlassFish disponible'
```

El SHA-256 corresponde al ZIP comprobado para este proyecto. También se puede descargar la distribución completa desde [Eclipse GlassFish](https://glassfish.org/download_gf8.html); no uses el JAR Embedded para este procedimiento.

## 3. Obtener el proyecto

Para obtener el código desde GitHub, con acceso al repositorio, ejecuta:

```bash
git clone https://github.com/Felix2114/Proyecto-Final-Web.git
cd Proyecto-Final-Web
git switch arranque-persistente
```

Elige la rama o revisión incluida en la entrega si el proyecto se ha integrado posteriormente en otra rama; asegúrate de que contiene este README y el perfil Maven `iniciar`. Los commits locales deben publicarse antes de que otra persona pueda descargarlos. Si recibiste la carpeta directamente, abre una terminal en su raíz:

```bash
cd '/ruta/a/Proyecto Editado'
```

En adelante, ejecuta los comandos de Maven y SQL desde la raíz del repositorio.

En VS Code abre esa carpeta. NetBeans permite abrir proyectos Maven seleccionando `compilacion-maven/`, pero su apertura y ejecución todavía **no se han verificado** en este entorno.

## 4. Preparar PostgreSQL persistente

Los comandos siguientes crean **una instancia independiente y vacía**, sin modificar la instancia PostgreSQL del sistema. Úsalos una sola vez, con tu usuario normal de Linux, no con `root`. Si ya preparaste esta base, conserva el directorio y pasa al apartado 5. No ejecutes `initdb` ni el llenado sobre datos existentes.

El ejemplo utiliza TCP `127.0.0.1:55437`. El puerto debe estar libre; compruébalo con `ss -ltn | grep ':55437 '`. Si está ocupado, detente y elige otro puerto libre, actualizándolo en **todos** los pasos siguientes. Los datos permanecerán en `~/.local/share/tiendasw-local/data` hasta que tú los elimines.

### 4.1 Crear e iniciar la instancia

```bash
export PGBIN=/usr/lib/postgresql/16/bin
export TIENDASW_PG_ROOT="$HOME/.local/share/tiendasw-local"

# Si esta ruta ya existe, se conserva y no se ejecuta initdb.
if [ -e "$TIENDASW_PG_ROOT/data" ]; then
  echo 'La ruta de datos ya existe. No continúes con la configuración inicial.'
else
  mkdir -p "$TIENDASW_PG_ROOT"
  chmod 700 "$TIENDASW_PG_ROOT"
  "$PGBIN/initdb" -D "$TIENDASW_PG_ROOT/data" --encoding=UTF8 \
    --auth-local=peer --auth-host=scram-sha-256
fi
```

Si `initdb` falla, detente y resuelve el error antes de continuar. Configura el puerto, el acceso solo local y el socket administrativo; después inicia la instancia:

```bash
cat >> "$TIENDASW_PG_ROOT/data/postgresql.conf" <<'CONFIG'
listen_addresses = '127.0.0.1'
port = 55437
unix_socket_directories = '/tmp'
CONFIG
"$PGBIN/pg_ctl" -D "$TIENDASW_PG_ROOT/data" \
  -l "$TIENDASW_PG_ROOT/postgresql.log" start
```

La conexión administrativa por socket usa `peer`: el administrador es tu usuario Linux, creado por `initdb`. La conexión TCP de la aplicación utiliza contraseña SCRAM. Para iniciar esta instancia manualmente en otra sesión, repite únicamente la última orden `pg_ctl`, después de definir `PGBIN` y `TIENDASW_PG_ROOT`. El perfil Maven también puede iniciarla cuando está detenida, si configuras las rutas del apartado 5.

### 4.2 Crear rol, base y tablas

En la misma terminal, desde la raíz del proyecto:

```bash
export PGHOST=/tmp PGPORT=55437 PGUSER="$(id -un)" PGCLIENTENCODING=UTF8

# Escribe dos veces una contraseña local nueva cuando se solicite.
createuser --login --no-superuser --no-createdb --no-createrole --pwprompt tiendasw_pruebas_app
createdb --encoding=UTF8 --template=template0 tiendasw_pruebas

psql -X -v ON_ERROR_STOP=1 -d tiendasw_pruebas -f script/pruebas/01_esquema.sql
psql -X -v ON_ERROR_STOP=1 -d tiendasw_pruebas -f script/pruebas/02_datos.sql
psql -X -v ON_ERROR_STOP=1 -d tiendasw_pruebas -f script/pruebas/03_permisos.sql
```

Detente si falla una orden. El nombre `tiendasw_pruebas` identifica una base local **persistente**, aunque conserve el nombre histórico; los scripts exigen exactamente ese nombre y el rol `tiendasw_pruebas_app`. `01` crea el esquema, `02` carga datos ficticios UTF-8 y `03` otorga permisos. No vuelvas a ejecutar el llenado sobre la base ya utilizada. `script/creacion.sql` y `script/llenado.sql` son referencias históricas, no los scripts de esta instalación.

Opcionalmente, solo sobre la carga inicial sin cambios, comprueba esquema, datos y permisos:

```bash
psql -X -v ON_ERROR_STOP=1 -d tiendasw_pruebas -f script/pruebas/04_verificacion.sql
```

`04` espera exactamente los datos iniciales, realiza operaciones dentro de una transacción y las revierte. Puede fallar legítimamente después de que hayas editado el catálogo; no es un paso de arranque.

Comprueba la conexión TCP con el rol de la aplicación. Introduce la contraseña que elegiste para ese rol:

```bash
psql -X -h 127.0.0.1 -p 55437 -U tiendasw_pruebas_app -d tiendasw_pruebas -W \
  -c 'SELECT count(*) AS articulos FROM articulo;'
```

La carga inicial contiene 13 artículos: 12 activos y uno dado de baja. Las contraseñas de **PostgreSQL** son independientes de las cuentas de la **aplicación**:

| Usuario de la aplicación | Contraseña ficticia | Perfil |
| --- | --- | --- |
| `adminprueba` | `Prueba123` | Administrador |
| `cliente01` | `Prueba123` | Cliente |
| `cliente02` | `Prueba123` | Cliente |

Son datos locales de ejemplo, no credenciales de producción.

## 5. Configurar la conexión y GlassFish

Crea un archivo privado fuera del repositorio. El ejemplo corresponde a las rutas de instalación anteriores; ajusta las rutas y el puerto si utilizaste otros:

```bash
mkdir -p ~/.config/proyecto-oscar
chmod 700 ~/.config/proyecto-oscar
umask 077
cat > ~/.config/proyecto-oscar/servidor.env <<'CONFIG'
GLASSFISH_HOME="$HOME/.local/opt/glassfish-8.0.5/glassfish8"
OSCAR_JAVA_HOME='/usr/lib/jvm/java-21-openjdk-amd64'
OSCAR_DOMAINS="$HOME/.local/share/tiendasw-local/domains"
OSCAR_PG_HOST='127.0.0.1'
OSCAR_PG_PORT='55437'
OSCAR_PG_DATA="$HOME/.local/share/tiendasw-local/data"
OSCAR_PG_CTL='/usr/lib/postgresql/16/bin/pg_ctl'
OSCAR_PG_LOG="$HOME/.local/share/tiendasw-local/postgresql.log"
TIENDASW_DB_URL='jdbc:postgresql://127.0.0.1:55437/tiendasw_pruebas'
TIENDASW_DB_USER='tiendasw_pruebas_app'
CONFIG
read -rs -p 'Contraseña local del rol PostgreSQL: ' TIENDASW_PASSWORD_LOCAL
printf '\n'
printf 'TIENDASW_DB_PASSWORD=%q\n' "$TIENDASW_PASSWORD_LOCAL" >> ~/.config/proyecto-oscar/servidor.env
unset TIENDASW_PASSWORD_LOCAL
chmod 600 ~/.config/proyecto-oscar/servidor.env
```

Introduce la contraseña del rol creado en el paso 4. El archivo es un script Bash privado: no lo compartas ni lo subas a Git. La aplicación requiere las tres variables JDBC; se proporcionan al proceso GlassFish y no se incluyen en el código ni en el WAR. Si PostgreSQL se administra como servicio, puedes omitir `OSCAR_PG_DATA`, `OSCAR_PG_CTL` y `OSCAR_PG_LOG`, e iniciar ese servicio antes de Maven. `OSCAR_CONFIG` permite seleccionar otro archivo de configuración.

En la máquina original ya configurada, el archivo usa rutas y una instancia propias en `~/.local/share/proyecto-oscar/`; no necesitas recrearlo para usarla. Cambiar este archivo no altera el entorno de un GlassFish ya iniciado: detén el dominio y vuelve a iniciarlo.

## 6. Compilar, desplegar y detener

### Arranque habitual con Maven y GlassFish 8

Desde la raíz del proyecto:

```bash
mvn -f compilacion-maven/pom.xml -P iniciar package
```

Maven compila con `--release 17`, ejecuta las pruebas unitarias y genera `compilacion-maven/target/proyectoUII.war`. El perfil comprueba PostgreSQL, inicia la instancia existente si hace falta, crea un dominio local dedicado `oscar` si no existe y despliega el WAR con contexto `/proyecto`. GlassFish usa el JDK 21 configurado. Este procedimiento no ejecuta los scripts de creación o llenado ni elimina datos.

Abre **[http://127.0.0.1:18080/proyecto/](http://127.0.0.1:18080/proyecto/)**. La primera ejecución descarga dependencias y puede tardar. El dominio permanece activo cuando termina Maven. El dominio local usa 18080 para HTTP, 18048 para administración y otros puertos derivados de la base 18000; esos puertos deben estar libres. El dominio se crea sin contraseña de administración y sus listeners se restringen a la computadora local: está destinado únicamente a desarrollo local.

Para detener GlassFish sin borrar los datos ni detener PostgreSQL:

```bash
mvn -f compilacion-maven/pom.xml -P detener validate
```

### Generar solo el WAR

```bash
mvn -f compilacion-maven/pom.xml clean package
```

El WAR queda en `compilacion-maven/target/proyectoUII.war`. Para desplegarlo en otro servidor, inicia ese servidor con las variables JDBC configuradas y despliega el WAR con la herramienta de administración correspondiente. Si el contexto no es `/proyecto` o el puerto es distinto, cambia la URL. `META-INF/context.xml` pertenece a Tomcat y Maven no lo empaqueta.

### Alternativa: desplegar en GlassFish 7.1.1 con Java 17

Esta opción es independiente del perfil de GlassFish 8 y usa los puertos HTTP `19080` y administración `19048`. Necesita la misma base local preparada y el WAR generado en el paso anterior. Comprueba que los puertos derivados de la base `19000` estén libres. Para una instalación nueva de GlassFish 7 completo:

```bash
mkdir -p ~/.local/opt/glassfish-7.1.1
curl -fL -o /tmp/glassfish-7.1.1.zip \
  https://repo.maven.apache.org/maven2/org/glassfish/main/distributions/glassfish/7.1.1/glassfish-7.1.1.zip
unzip -q /tmp/glassfish-7.1.1.zip -d ~/.local/opt/glassfish-7.1.1
```

Si esa carpeta ya contiene una instalación, consérvala y usa la ruta a su `bin/asadmin`. Configura Java 17 y crea el dominio solo la primera vez:

```bash
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export PATH="$JAVA_HOME/bin:$PATH"
export AS7="$HOME/.local/opt/glassfish-7.1.1/glassfish7/bin/asadmin"
export DOMINIOS7="$HOME/.local/share/tiendasw-local/domains-gf7"
mkdir -p "$DOMINIOS7"
if [ ! -d "$DOMINIOS7/oscar7" ]; then
  "$AS7" create-domain --domaindir "$DOMINIOS7" --portbase 19000 --nopassword=true oscar7
  sed -i 's/address="0\.0\.0\.0"/address="127.0.0.1"/g' "$DOMINIOS7/oscar7/config/domain.xml"
  perl -i -pe 'if (/<network-listener\b/ && !/\baddress=/) { s/<network-listener /<network-listener address="127.0.0.1" / }' "$DOMINIOS7/oscar7/config/domain.xml"
fi
```

Con PostgreSQL iniciado, carga las variables JDBC antes de arrancar el dominio y despliega el WAR desde la raíz del proyecto:

```bash
set -a
source ~/.config/proyecto-oscar/servidor.env
set +a
setsid --wait "$AS7" start-domain --domaindir "$DOMINIOS7" oscar7
"$AS7" --host 127.0.0.1 --port 19048 deploy --force=true --name proyecto \
  --contextroot /proyecto "$PWD/compilacion-maven/target/proyectoUII.war"
unset TIENDASW_DB_PASSWORD
```

Abre [http://127.0.0.1:19080/proyecto/](http://127.0.0.1:19080/proyecto/). En esta opción debes iniciar PostgreSQL previamente; si GlassFish ya estaba activo y cambiaste la conexión, detén y vuelve a iniciar el dominio para que reciba el nuevo entorno. Para detenerlo sin detener la base:

```bash
JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64 "$AS7" stop-domain --domaindir "$DOMINIOS7" oscar7
```

Al igual que el dominio de desarrollo de GlassFish 8, este dominio se crea sin contraseña administrativa y se limita a la interfaz local. La alternativa se comprobó con inicio y catálogo sobre una instancia PostgreSQL independiente; no equivale a repetir todos los flujos de la aplicación.

## 7. Pruebas

Pruebas unitarias y empaquetado, sin conexión a base ni servidor:

```bash
mvn -f compilacion-maven/pom.xml clean verify
```

La última ejecución comprobada tuvo **34 pruebas unitarias** correctas. Las tres pruebas de integración local se omiten si no se activan. Para ejecutarlas, inicia primero la aplicación según el apartado 6 y usa la configuración privada del apartado 5:

```bash
( set -a; source ~/.config/proyecto-oscar/servidor.env; set +a; export OSCAR_INTEGRACION_LOCAL=1; mvn -f compilacion-maven/pom.xml verify )
```

Las tres pruebas Java adicionales son de solo lectura: comprueban JDBC, inicio, catálogo público y denegación de edición a visitantes. Si configuraste `OSCAR_CONFIG` con otra ruta, sustituye la ruta del `source`. Las antiguas verificaciones Python fueron retiradas; actualmente no hay una ejecución automatizada equivalente que cubra todos los casos de login, sesiones y CRUD. `JdbcAisladoProbe` y `CatalogoAisladoProbe` permanecen en el código de pruebas, pero Maven no los ejecuta automáticamente.

## 8. Problemas conocidos

- Las contraseñas de las cuentas de la aplicación se almacenan en texto plano. No uses esta configuración ni los usuarios ficticios en producción.
- Registro de clientes y compra son prototipos heredados y no se consideran funcionalidades terminadas. No se ha probado la apertura desde NetBeans ni todos los navegadores.
- GlassFish 8.0.5 registró `NotBoundException: 127.0.0.1` en JMX durante una parada. La parada y el reinicio posteriores funcionaron; queda por investigar el mensaje.
- Si el catálogo o el login fallan, comprueba PostgreSQL, la contraseña del rol, las variables JDBC y `OSCAR_DOMAINS/oscar/logs/server.log`. Si falta la configuración, el arranque falla en vez de crear una base nueva. Para puertos ocupados, detén el servicio que corresponda o adapta el despliegue; el script fija 18000 como base de puertos de GlassFish.
- Los datos iniciales incluyen fechas históricas; la validación y visualización de otras zonas horarias y casos límite requieren nuevas comprobaciones.

## 9. Estructura y atribuciones

- `proyectoUII/`: fuentes Java, vistas, recursos y configuración histórica de NetBeans.
- `compilacion-maven/`: compilación WAR y pruebas Java.
- `bin/servidor-local.sh`: arranque y parada invocados por los perfiles Maven.
- `script/pruebas/`: esquema y datos ficticios corregidos; `script/` conserva scripts históricos.
- `VP/`, `imagenes/` y `diagramas/actualizados/`: material histórico y propuestas de diagramas.
- `documentación/`: [informe actualizado de diagnóstico y plan](documentación/INFORME-DIAGNOSTICO-Y-PLAN.pdf), su fuente HTML y el PDF inicial conservado como referencia. Los informes de trabajo situados en `../documentación/` están fuera del repositorio y no acompañan necesariamente a un clon.
- `documentación/presentacion/`: [presentación editable](documentación/presentacion/PRESENTACION-MIGRACION.pptx), [versión PDF](documentación/presentacion/PRESENTACION-MIGRACION.pdf) y [guía de exposición y demostración](documentación/presentacion/GUIA-EXPOSICION.md).

El proyecto se basa en el material académico de 2012 proporcionado para la actividad; no se atribuye una autoría individual que no conste en ese material. Las herramientas y bibliotecas pertenecen a sus respectivos proyectos y conservan sus propias licencias:

- [Eclipse GlassFish 8 y requisitos de Java](https://glassfish.org/download_gf8.html); [GlassFish 7.1.1](https://glassfish.org/download.html).
- [Jakarta EE y sus especificaciones](https://jakarta.ee/specifications/) y [Jakarta Faces](https://jakarta.ee/specifications/faces/).
- [Apache Maven](https://maven.apache.org/), [Compiler Plugin](https://maven.apache.org/plugins/maven-compiler-plugin/) y [Exec Maven Plugin](https://www.mojohaus.org/exec-maven-plugin/).
- [PostgreSQL 16](https://www.postgresql.org/docs/16/) y [PostgreSQL JDBC](https://jdbc.postgresql.org/).
- [JUnit 5](https://junit.org/junit5/) y [Mockito](https://site.mockito.org/).

Las fechas y porcentajes del enunciado de 2012 son históricos; para esta entrega rigen la fecha y la rúbrica actuales del docente.
