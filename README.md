# Proyecto Final Web

Proyecto web heredado de catálogo de software, migrado a Java 17 y Jakarta EE con PostgreSQL. El WAR compilado para Java 17 se ha probado con GlassFish 7.1.1 y Java 17, y con GlassFish 8.0.5 y Java 21, con datos aislados.

## Contenido

- `proyectoUII/`: código Java, vistas, recursos y configuración original de NetBeans y Ant.
- `compilacion-maven/`: configuración Maven del WAR y pruebas Java, con fuentes y vistas en `proyectoUII/`.
- `documentación/`: PDF del diagnóstico del proyecto.
- `script/`: scripts históricos de creación y llenado de la base de datos.
- `script/pruebas/`: scripts UTF-8 para una base aislada PostgreSQL 16.
- `imagenes/`: imágenes de los diagramas originales.
- `VP/`: proyecto original de Visual Paradigm y revisiones históricas.
- `diagramas/`: inventario, propuestas actuales de clases, secuencias y esquema físico, y verificación aislada del esquema.

## Datos y configuración históricos

Los scripts históricos y los datos de prueba incluyen usuarios y contraseñas de ejemplo. Deben usarse únicamente en un entorno local y aislado; **no son credenciales aptas para producción**. La contraseña de la conexión JDBC se proporciona fuera del código. No se deben añadir credenciales reales ni archivos de configuración privados al repositorio.

Las carpetas generadas `proyectoUII/build/`, `proyectoUII/dist/` y `compilacion-maven/target/` no se versionan. La copia recibida de `build/` contiene bibliotecas antiguas y `dist/` contiene un WAR histórico; un clon no incluye esos artefactos.

El [inventario de diagramas](diagramas/README.md) compara el material de 2012 con la aplicación actual y enlaza las propuestas en PNG, SVG y Mermaid. El proyecto Visual Paradigm histórico se conserva sin editar; las propuestas nuevas no están incorporadas al `.vpp` y requieren revisión. El inventario también explica cómo verificar el esquema físico y abrir el proyecto Maven desde NetBeans o Visual Studio Code.

Para compilar con JDK 17 y ejecutar las pruebas Java, entra en `compilacion-maven/` y ejecuta `mvn clean verify`. El WAR se genera en `compilacion-maven/target/proyectoUII.war`. La compilación y el despliegue inicial no demuestran que todos los flujos funcionen.

## CDI y base de pruebas

Los beans CDI conservan los nombres usados por las vistas: `oConsArticulos` y `oLogin` tienen ámbito de petición; `oIdentificado` y `oEdicion`, de sesión. El login modifica la instancia CDI de `oIdentificado`; al cerrar sesión se invalida la sesión HTTP. Las clases de datos relacionadas son serializables y no serializan sus objetos de acceso a datos.

El catálogo principal utiliza además `oCatalogo`, con ámbito de vista: cada vista conserva sus filtros y su página sin compartirlos con otras sesiones o pestañas.

Para configurar PostgreSQL fuera del código define en el entorno del servidor **las tres** variables `TIENDASW_DB_URL`, `TIENDASW_DB_USER` y `TIENDASW_DB_PASSWORD`. Por ejemplo, la URL de la base local aislada preparada para este proyecto es `jdbc:postgresql://127.0.0.1:55437/tiendasw_pruebas`. La contraseña del rol debe suministrarse localmente y mantenerse fuera del repositorio. Si falta alguna variable o contiene solo espacios, la conexión falla; ya no existe la conexión histórica predeterminada. Define las variables en el proceso que **inicia GlassFish**, no solo en una terminal posterior a su arranque. Por ejemplo, para una instancia local aislada ya preparada:

```bash
export TIENDASW_DB_URL='jdbc:postgresql://127.0.0.1:55437/tiendasw_pruebas'
export TIENDASW_DB_USER='tiendasw_pruebas_app'
read -rs TIENDASW_DB_PASSWORD
export TIENDASW_DB_PASSWORD
# Iniciar GlassFish desde esta misma terminal, según la instalación local.
```

Introduce la contraseña local al solicitarla, sin guardarla en el repositorio. Si GlassFish funciona como servicio, configura su entorno mediante el mecanismo protegido de ese servicio y reinícialo. El proyecto usa `DriverManager` y variables de entorno en lugar de un pool JNDI: el controlador PostgreSQL 42.7.15 viene en el WAR y cada operación cierra su conexión. Esta opción facilita pruebas sin configurar recursos propios del servidor, pero no proporciona un pool administrado. La contraseña de las cuentas de la aplicación continúa almacenada en texto plano en el esquema heredado; su sustitución requiere una migración de autenticación posterior.

### Cambios de acceso a datos

Las búsquedas y operaciones de artículos, usuarios y clientes utilizan parámetros JDBC, y las conexiones, sentencias y resultados se cierran incluso si ocurre un error. Las operaciones individuales se confirman con el modo automático de JDBC; el alta de cliente escribe usuario y cliente en una sola transacción y revierte ambas inserciones si falla alguna. La sentencia heredada de alta de cliente tenía errores de sintaxis: ahora puede completar esa operación desde el modelo, aunque la pantalla de registro sigue sin estar terminada. La baja de artículos sigue siendo lógica.

Las cadenas se leen tal como las devuelve PostgreSQL: ya no se sustituyen comillas dobles por `&quot;` dentro de los datos. Los teléfonos opcionales nulos se conservan como `null`. Las fechas se transfieren como tipo SQL `DATE`. La configuración incompleta produce un error en vez de usar credenciales históricas, por lo que es obligatorio configurar las variables antes del despliegue. El inicio de sesión informa un error genérico si la base no está disponible.

### Crear una base local de prueba persistente

Utiliza una instancia PostgreSQL 16 aislada y vacía. Comprueba primero que no existan allí la base `tiendasw_pruebas` ni el rol `tiendasw_pruebas_app`: los roles pertenecen al clúster completo. Desde la raíz del proyecto, sustituye los valores entre `<...>` por los de esa instancia y un administrador de prueba, y ejecuta en orden:

```bash
export PGHOST='<host_o_socket_aislado>' PGPORT='<puerto_aislado>' PGUSER='<administrador_local>'
export PGCLIENTENCODING=UTF8
createuser --login --pwprompt tiendasw_pruebas_app
createdb --encoding=UTF8 --template=template0 tiendasw_pruebas
psql -X -v ON_ERROR_STOP=1 -d tiendasw_pruebas -f script/pruebas/01_esquema.sql
psql -X -v ON_ERROR_STOP=1 -d tiendasw_pruebas -f script/pruebas/02_datos.sql
psql -X -v ON_ERROR_STOP=1 -d tiendasw_pruebas -f script/pruebas/03_permisos.sql
psql -X -v ON_ERROR_STOP=1 -d tiendasw_pruebas -f script/pruebas/04_verificacion.sql
```

`createuser` pide una contraseña de base de datos local. El administrador debe poder crear el rol, crear la base y conceder permisos. La instancia debe permitir las conexiones según su configuración de autenticación. Detente si falla un paso; los scripts no reinician una base existente ni deben repetirse sobre datos ya cargados. En esa base, las cuentas **ficticias** de la aplicación son `adminprueba` y `cliente01`, ambas con contraseña `Prueba123`; son distintas del rol de PostgreSQL y no son aptas para producción.

### Verificación y revisión visual en instancias temporales

Requiere Python 3, PostgreSQL 16 con `pg_config`, `initdb`, `pg_ctl` y `psql`, JDK 17 y el WAR compilado. Ejecuta como usuario normal, no como `root`. Para descargar GlassFish Embedded Web 7.1.1 a la caché Maven y ejecutar la prueba desde la raíz de `Proyecto Editado`:

```bash
export JAVA_HOME=/ruta/al/jdk-17
export PATH="$JAVA_HOME/bin:$PATH"
mvn -f compilacion-maven/pom.xml clean verify
mvn -f compilacion-maven/pom.xml org.apache.maven.plugins:maven-dependency-plugin:3.8.1:get \
  -Dartifact=org.glassfish.main.extras:glassfish-embedded-web:7.1.1 -Dtransitive=false
python3 compilacion-maven/src/test/python/verificar_cdi_aislado.py
```

Para inspeccionar el WAR y ejecutar la prueba con la distribución completa de GlassFish 7.1.1, en vez de la versión Embedded, usa:

```bash
export JAVA_HOME=/ruta/al/jdk-17
export PATH="$JAVA_HOME/bin:$PATH"
export GLASSFISH_HOME=/ruta/a/glassfish7
mvn -f compilacion-maven/pom.xml clean verify
python3 compilacion-maven/src/test/python/verificar_war.py
python3 compilacion-maven/src/test/python/verificar_cdi_aislado.py
```

`GLASSFISH_HOME` debe contener `bin/asadmin`. En la máquina donde se realizó la verificación se preparó la distribución completa en `$HOME/.local/opt/glassfish-7.1.1`. Para **revisar las pantallas en un navegador**, agrega `OSCAR_PAUSA_VISUAL=1` al último comando desde una terminal interactiva:

```bash
OSCAR_PAUSA_VISUAL=1 python3 compilacion-maven/src/test/python/verificar_cdi_aislado.py
```

Después de las comprobaciones, el programa muestra una dirección `http://127.0.0.1:<puerto>/proyecto/` y se queda esperando. Las cuentas ficticias son `adminprueba` / `Prueba123` y `cliente01` / `Prueba123`. Presiona Enter en esa terminal para terminar la prueba, detener los servidores y eliminar la base temporal. La ejecución realiza altas y bajas de prueba antes de la pausa. La URL deja de funcionar al terminar.

La prueba del servidor completo crea un dominio temporal sin contraseña de administración, con sus servicios restringidos a loopback; no modifica el dominio predeterminado de GlassFish. Para guardar una copia del registro anterior a la caída de base de datos provocada por la prueba, define `OSCAR_LOG_FILE=/ruta/local/al/archivo.log`; los registros pueden contener detalles del entorno y no deben subirse al repositorio. Sin `GLASSFISH_HOME` se usa la versión Embedded. Si el JAR de Embedded está en otro lugar, proporciona su ruta mediante `GLASSFISH_EMBEDDED_JAR`. La prueba levanta un clúster PostgreSQL desechable y GlassFish en puertos locales, crea y carga una base de prueba, y elimina los datos temporales al terminar. PostgreSQL usa `trust` únicamente en esa instancia temporal, escuchando solo en `127.0.0.1`. No usa ni modifica la instancia PostgreSQL persistente.

La prueba automatiza bienvenida, login válido e inválido, catálogo público, navegación y recursos con el contexto `/proyecto`, alta, modificación y baja lógica por el administrador, dos sesiones simultáneas y logout. También comprueba que visitante y cliente reciben HTTP 403 en las rutas directas y al enviar formularios reales de alta, edición y baja de otra sesión, que no pueden alterar datos mediante botones falsificados del catálogo y que una sesión invalidada no puede reutilizar un formulario. Además comprueba JDBC con acentos, comillas y apóstrofos, intentos de inyección, alta de cliente y rollback, cierre de conexiones y fecha de fin de año. Al final detiene PostgreSQL temporal y verifica el mensaje del login ante un fallo de conexión. También comprueba identificadores de las filas y fechas de fin de año. Es una comprobación HTTP separada: **no se ejecuta automáticamente con `mvn verify`**. El alta de clientes se comprueba directamente en JDBC, no mediante su pantalla; la prueba no acredita todos los flujos ni la pasivación real de CDI.

La matriz de regresión compara estos flujos con una copia reconstruida de las fuentes originales e incluye los comandos, resultados y límites de esa comparación. En este espacio de trabajo se encuentra en `../documentación/MATRIZ-REGRESION.md`, fuera del repositorio, junto con las capturas; esos archivos no están incluidos en un clon. Las fechas se verificaron en UTC y Ciudad de México, con las diferencias allí documentadas.

### Comparación de GlassFish 7 y 8

Se compiló una sola vez con JDK 17 y `--release 17`; se desplegó el mismo WAR, identificado por SHA-256, en ambos entornos completos. Cada ejecución utilizó un dominio GlassFish y una base PostgreSQL 16 desechables con los mismos datos ficticios.

| Prueba | GlassFish 7.1.1 + Java 17 | GlassFish 8.0.5 + Java 21 |
| --- | --- | --- |
| Compilación del WAR | Aprobada; 34 pruebas Java | Mismo WAR compilado para Java 17 |
| Despliegue e inicio | Aprobados | Aprobados |
| Catálogo público | Aprobado | Aprobado |
| Login y logout | Aprobados | Aprobados |
| Alta y modificación como administrador | Aprobadas | Aprobadas |
| Baja lógica | Aprobada; fila conservada | Aprobada; fila conservada |
| Permisos y dos sesiones | Aprobados en los casos automatizados | Aprobados en los casos automatizados |

GlassFish 8 implementa Jakarta EE 11 y [requiere JDK 21 o posterior](https://glassfish.org/download_gf8.html): el requisito de compilar con Java 17 se cumple mediante `--release 17`, pero el proceso del servidor 8 se ejecuta con Java 21. No se encontraron incompatibilidades en los flujos probados. El registro de clientes y la compra siguen siendo prototipos; no se verificó NetBeans ni se hizo una revisión visual específica de GlassFish 8. En este espacio de trabajo, el informe y las salidas están en `../documentación/VERIFICACION-GLASSFISH-8.md` y `../documentación/evidencias-glassfish8/`, fuera del repositorio.

Para repetir ambas pruebas con **el mismo WAR**, desde la raíz del repositorio y con PostgreSQL 16 y Python 3 disponibles, ajusta las rutas locales y ejecuta en orden:

```bash
export JAVA_HOME=/ruta/al/jdk-17
export PATH="$JAVA_HOME/bin:$PATH"
mvn -f compilacion-maven/pom.xml clean verify
python3 compilacion-maven/src/test/python/verificar_war.py
JAVA_HOME=/ruta/al/jdk-17 GLASSFISH_HOME=/ruta/a/glassfish7 \
  TZ=America/Mexico_City python3 compilacion-maven/src/test/python/verificar_cdi_aislado.py
JAVA_HOME=/ruta/al/jdk-21 GLASSFISH_HOME=/ruta/a/glassfish8 \
  TZ=America/Mexico_City python3 compilacion-maven/src/test/python/verificar_cdi_aislado.py
```

Cada `GLASSFISH_HOME` debe contener `bin/asadmin`. La prueba imprime el SHA-256 del WAR preparado para cada despliegue: comprueba que coincide. Descarga las distribuciones desde [Eclipse GlassFish](https://glassfish.org/download.html); usa una instalación separada para cada versión. Las pruebas HTTP no forman parte de `mvn verify` y se ejecutan secuencialmente para evitar conflictos de puertos.

## Acceso a la administración de productos

El catálogo es público. Solo la sesión autenticada como administrador puede registrar, modificar o dar de baja un artículo. `FiltroAcceso` está registrado para las rutas directas `/faces/articuloEdicion.xhtml` y `/articuloEdicion.xhtml`: un visitante o cliente recibe HTTP 403. La acción `oEdicion.almacena` vuelve a comprobar el rol justo antes de ejecutar cualquiera de las tres operaciones; esta segunda comprobación también cubre la navegación interna de Faces desde el catálogo. La baja sigue siendo lógica.

Esto corrige una debilidad heredada: el filtro no estaba registrado y solo verificaba la existencia de una sesión identificada; la acción de guardado no comprobaba el rol. Ocultar los botones no era una autorización suficiente. Una operación desconocida ya no se interpreta como modificación. El rol se establece al iniciar sesión según el tipo de usuario consultado; cambiar el rol en la base no revoca por sí mismo una sesión ya iniciada. Si se agrega otro controlador que escriba artículos, deberá comprobar la autorización antes de llamar al modelo.

## Búsqueda y paginación del catálogo

En **Consultar catálogo**, escribe parte del nombre, la marca o la categoría y pulsa **Filtrar**. Los campos se pueden combinar; los espacios al principio y al final se eliminan. **Limpiar filtros** vuelve a mostrar todos los productos activos. Los botones **Anterior** y **Siguiente** muestran hasta 10 productos por página y el indicador señala la página y el total. Cuando no hay coincidencias aparece un mensaje. El catálogo sigue siendo público y las acciones de administración siguen reservadas al administrador.

Los valores se pasan a PostgreSQL mediante parámetros; `%`, `_` y `!` se buscan como caracteres literales. La búsqueda utiliza `ILIKE`: las reglas concretas de mayúsculas y minúsculas dependen de la configuración regional de la base, y los acentos no se eliminan. Se ordena por nombre y después por clave única para desempatar. La base cuenta los resultados y devuelve solo la página solicitada con `LIMIT` y `OFFSET`; ambas consultas comparten una instantánea de lectura. Entre páginas, las altas o bajas concurrentes pueden desplazar resultados. Al filtrar o limpiar se vuelve a la primera página. Al regresar de una edición se abre una vista nueva con filtros vacíos; vuelve a filtrar si lo necesitas.

La prueba aislada comprueba filtros combinados, sin resultados, caracteres especiales, bajas lógicas, páginas con menos de 10, exactamente 10 y más de 10 resultados, última página y empates de nombre. La prueba HTTP añade navegación, cambio de filtros desde otra página, limpieza, edición por administrador y separación de sesiones y vistas. Se ejecuta con el comando de verificación aislada indicado arriba, por separado de `mvn verify`. Las variantes históricas `consultarCatalogo_1.xhtml` y `consultarCatalogo_2.xhtml` siguen siendo prototipos y no incorporan esta función.

## Pruebas automatizadas

Las pruebas están en `compilacion-maven/src/test/`:

| Tipo | Cobertura | Ejecución |
| --- | --- | --- |
| JUnit | Validadores, fechas recibidas como `Date`, límites y cálculo de páginas, preparación de filtros, autorización, configuración JDBC y serialización | `mvn -f compilacion-maven/pom.xml clean verify` con JDK 17 |
| Integración JDBC y HTTP | PostgreSQL, login, catálogo, CRUD, baja lógica, filtros, sesiones, permisos y despliegue GlassFish | `verificar_cdi_aislado.py`, después de compilar |
| Contenido del WAR | Bytecode Java 17, controlador JDBC y ausencia de bibliotecas Faces empaquetadas | `python3 compilacion-maven/src/test/python/verificar_war.py` |

Las pruebas JUnit simulan las dependencias externas y no necesitan iniciar PostgreSQL ni GlassFish. La prueba de integración requiere Python 3, ejecutables de PostgreSQL 16 y una distribución GlassFish; crea y destruye su propia base y dominio temporales. Los comandos completos para GlassFish 7 y 8 están en **Comparación de GlassFish 7 y 8**. Cada ejecución reconstruye datos ficticios; no usa la instancia persistente. Ejecuta las pruebas en secuencia y como usuario normal. **`mvn verify` no ejecuta por sí solo las pruebas JDBC ni HTTP**: `JdbcAisladoProbe` y `CatalogoAisladoProbe` se ejecutan mediante el script de integración.

Las fechas imposibles como `2020-02-30` se rechazan durante la conversión de Faces, comprobada por HTTP. `ValidarFechaSalida` recibe un `Date` ya convertido y comprueba su representación; sus pruebas unitarias no pretenden validar por sí solas fechas de texto. Las pruebas no sustituyen una auditoría de seguridad ni una prueba de pasivación real de CDI.

## Vistas y configuración de GlassFish

Las vistas y plantillas utilizan los espacios de nombres de Jakarta Faces 4 y Jakarta Tags. `web.xml` mantiene `/faces/*`, la bienvenida `faces/index.xhtml` y el tiempo de sesión de 30 minutos. Para conservar las fechas al mostrarlas y guardarlas, los convertidores usan la zona horaria del servidor, el patrón `yyyy-MM-dd` y ya no se suma un día al modificar un artículo. Se ha probado el 31 de diciembre en UTC y `America/Mexico_City`; deben verificarse otras zonas y fechas antes de producción.

`WEB-INF/beans.xml` declara explícitamente el descubrimiento CDI `annotated`. No se necesita `faces-config.xml` para los flujos comprobados. El `META-INF/context.xml` histórico se conserva como referencia de Tomcat, pero Maven no lo incluye en el WAR para GlassFish; el contexto de despliegue se configura en el servidor. La aplicación se probó con GlassFish completo y GlassFish Embedded Web 7.1.1 con Java 17, y GlassFish completo 8.0.5 con Java 21, usando PostgreSQL 16 temporal. No se ha probado desde NetBeans.

El registro de clientes y la variante de catálogo con compra son prototipos heredados: sus destinos y JavaScript no están completos y no se han habilitado como funcionalidades terminadas. Algunas imágenes referenciadas por selectores CSS históricos que no se usan en las vistas revisadas tampoco están disponibles. Se revisaron visualmente inicio, catálogo y login en Chrome de escritorio; queda pendiente la revisión del usuario, otras resoluciones y las pantallas secundarias.
