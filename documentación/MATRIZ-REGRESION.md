# Matriz de regresión de la migración

Fecha: 16 de diciembre de 2026. Rama de trabajo: `regresion-flujos`.

## Alcance y línea base

Se compararon las fuentes recibidas en `Proyecto Original/proyectoUII` con las fuentes migradas de `Proyecto Editado`. Para evitar modificar el original, se compilaron sus archivos Java en una carpeta temporal con JDK 17 y `--release 8`, y se empaquetaron con sus XHTML y las bibliotecas históricas de `build/web/WEB-INF/lib`. **Únicamente en la clase compilada de esa copia** se sustituyeron las constantes JDBC por las de una base temporal. Se ejecutó en Tomcat 9.0.98 con sus bibliotecas JSF históricas. No se conoce ni se reprodujo necesariamente el servidor, el JDK o la zona horaria de producción de 2012.

El WAR histórico de `Proyecto Original/proyectoUII/dist/` no coincide con todas las vistas fuente recibidas: difieren, entre otras, `login.xhtml`, `consultarCatalogo.xhtml` y `articuloEdicion.xhtml`. Por ello la línea base es la **reconstrucción de las fuentes**, no ese WAR ni una instalación histórica verificada. El WAR histórico tiene SHA-256 `0af2acd101746aca1f88b4bc9d1759cf1d3063987c32a16548b72f48e31cc010`.

La versión migrada se compiló con OpenJDK 17.0.21 y Maven 3.8.7; se desplegó en GlassFish completo 7.1.1. Ambas versiones se ejecutaron con PostgreSQL 16.15, en clústeres temporales separados y con los mismos scripts corregidos de `script/pruebas/`. Esos datos son ficticios; no se utilizaron los scripts de llenado históricos sin corregir ni una base persistente. Cada clúster se eliminó al acabar. Las pruebas cubren las zonas `UTC` y `America/Mexico_City`; para comparar las fechas se fijó el artículo `SW00001` inicialmente al 31 de diciembre de 2020.

La columna **estado** evalúa el criterio pedido para la versión migrada. La comparación describe lo que se pudo observar en la copia original; no acredita equivalencia en casos no ensayados. Los resultados brutos están en [evidencias-regresion](evidencias-regresion/). Las pruebas de integración hacen peticiones HTTP reales y verificaciones SQL, pero no sustituyen una revisión manual completa ni una auditoría de seguridad.

## Resultados

| Prueba | Estado migrado | Evidencia y comparación con las fuentes originales reconstruidas |
| --- | --- | --- |
| Inicio | Aprobado | HTTP 200, marca, plantilla y recursos principales en ambas versiones. Las capturas muestran la misma estructura; el contraste del texto sobre fondo oscuro se mejoró en la migrada, por lo que la presentación no es idéntica. |
| Catálogo público | Aprobado | Visitante sin sesión consulta el catálogo y el artículo de prueba en ambas. La migrada verifica también 12 imágenes y que no aparecen acciones administrativas. No se compararon datos de producción. |
| Login válido | Aprobado | Administrador y cliente iniciaron sesión y mostraron su identidad en ambas. Se utilizaron únicamente cuentas ficticias. |
| Login inválido | Aprobado | Contraseña incorrecta no inicia sesión en ninguna de las dos. La migrada muestra un error; en la copia original no se observó mensaje y la vista fuente no tiene un componente de mensajes. Esto es una diferencia visible. |
| Alta | Aprobado | Administrador crea un artículo ficticio y se comprueba su registro en PostgreSQL en ambas. En la migrada se verifica además el rechazo de formularios enviados por visitante y cliente. La protección del original frente a formularios falsificados no se probó mediante explotación. |
| Modificación | Aprobado | Administrador modifica el artículo y se consulta el resultado en la base en ambas. La fecha presenta diferencias según zona horaria; ver abajo. La migrada también rechaza acciones de sesiones sin permiso. |
| Baja lógica | Aprobado | Administrador da de baja el artículo y deja de aparecer en el catálogo en ambas ejecuciones. |
| Conservación en base | Aprobado | La fila sigue existiendo con `bajalogica=1` en ambas bases temporales. |
| Logout | Aprobado | Se elimina la identidad y se rechaza la cookie de sesión anterior en ambas; la sesión del cliente permanece. La migrada también rechaza el formulario de administración anterior al cierre. Esa última reutilización no se probó en el original. |
| Acceso directo y permisos | Aprobado | La migrada devuelve HTTP 403 a visitante y cliente en las rutas protegidas y rechaza envíos de formularios reales y manipulados; se comprueba que no cambian los datos. El original respondió HTTP 200 con una vista restringida y sin campos para ambos usuarios. Su filtro no estaba registrado y la acción no comprobaba el rol; no se ejecutó un ataque sobre la copia original, así que no se afirma equivalencia de protección. |
| Fechas | Aprobado para el criterio de conservar la fecha introducida | Se comprobaron fecha normal, fin e inicio de año y día bisiesto. En UTC la copia original añade un día; en Ciudad de México las fechas probadas coinciden. La baja original también muestra un año incorrecto en fin de año. Hay diferencias observadas, no equivalencia universal. |
| Validadores | Aprobado para casos probados | La migrada muestra errores para usuario corto, contraseña y fecha inválida; se comprueba que una fecha imposible no se guarde. El original rechaza usuario corto y fecha imposible en estos ensayos, pero no se observó mensaje. No se compararon todas las combinaciones de todos los validadores. |
| Recursos | Aprobado para pantallas principales | Se inspeccionaron inicio, catálogo y login en Chrome de escritorio, y se comprobaron peticiones de recursos principales. No se revisaron todas las imágenes, selectores CSS históricos, navegadores o tamaños. |
| Dos sesiones | Aprobado | Administrador y cliente ven su propia identidad sin ver la del otro; tras el cierre del administrador, el cliente sigue autenticado. Observado en ambas copias. No se probó pasivación CDI ni múltiples nodos. |

**No comprobado:** equivalencia con la instalación real de 2012 y su base original; reproducción del WAR histórico tal cual; registro de clientes y compra como funcionalidades terminadas; todas las pantallas secundarias, tamaños de pantalla y navegadores; NetBeans y GlassFish 8. La revisión de las capturas por el usuario sigue pendiente. Estas limitaciones no se contabilizan como aprobadas.

## Fechas: observaciones concretas

Cada fecha se introdujo mediante el formulario de modificación y se leyó el valor guardado en PostgreSQL:

| Fecha escrita | Original en UTC | Original en Ciudad de México | Migrada en ambas zonas |
| --- | --- | --- | --- |
| 2019-06-15 | 2019-06-16 | 2019-06-15 | 2019-06-15 |
| 2020-12-31 | 2021-01-01 | 2020-12-31 | 2020-12-31 |
| 2021-01-01 | 2021-01-02 | 2021-01-01 | 2021-01-01 |
| 2020-02-29 | 2020-03-01 | 2020-02-29 | 2020-02-29 |

El código original suma un día al modificar. Los resultados son compatibles con que la suma compense un desfase de conversión en Ciudad de México, pero no demuestran que esa fuera la intención original; en UTC produce un día adicional. La migración ya había retirado esa suma y configurado los convertidores para la zona del servidor. En las dos zonas ensayadas se guarda y vuelve a mostrar la fecha introducida; esto **cambia** el resultado observado en UTC y no prueba el comportamiento en otras zonas ni en producción.

Además, con `2020-12-31` establecido directamente en la base temporal para aislar la presentación, el formulario de baja original mostró `2021-12-31` en ambas zonas; usa `YYYY`, año basado en semana. El formulario migrado mostró `2020-12-31`. La migración utiliza `yyyy`, año calendario. Es una corrección ya presente en la versión migrada; no se ha acordado con el usuario conservar el error histórico. La fecha imposible `2020-02-30` no modificó el valor almacenado en ninguno de los dos ensayos; la migrada sí mostró un mensaje de validación.

## Evidencias visuales

Se tomaron capturas con Chrome a 1440 × 1000, usando los mismos datos de prueba y antes de las operaciones que los alteran. Se guardaron fuera del repositorio en `documentación/capturas-regresion/`, junto a `Proyecto Editado`:

- `original-inicio.png` y `migrado-inicio.png`.
- `original-catalogo.png` y `migrado-catalogo.png`.
- `original-login.png` y `migrado-login.png`.

Las imágenes se encuentran en esta máquina y **no viajan con el repositorio**. Queda pendiente que el usuario las revise y que se capturen los estados de administración, errores y otras resoluciones.

## Repetir la comparación

Desde la raíz de `Proyecto Editado`, con JDK 17, Maven, Python 3 y herramientas locales de PostgreSQL 16 (`pg_config`, `initdb`, `pg_ctl`, `psql`), como usuario normal:

```bash
export JAVA_HOME=/ruta/al/jdk-17
export PATH="$JAVA_HOME/bin:$PATH"
mvn -f compilacion-maven/pom.xml clean verify
python3 compilacion-maven/src/test/python/verificar_war.py
export GLASSFISH_HOME=/ruta/a/glassfish-7.1.1
TZ=UTC python3 compilacion-maven/src/test/python/verificar_cdi_aislado.py
TZ=America/Mexico_City python3 compilacion-maven/src/test/python/verificar_cdi_aislado.py
```

Para la copia de referencia, disponer de Tomcat 9.0.98 y del directorio `Proyecto Original/proyectoUII` con las bibliotecas históricas en `build/web/WEB-INF/lib`. El original no forma parte de un clon del repositorio. Por ejemplo, para preparar Tomcat en una carpeta temporal y ejecutar la comparación:

```bash
mkdir -p /tmp/oscar-tomcat
curl -fL -o /tmp/oscar-tomcat/tomcat.zip https://repo.maven.apache.org/maven2/org/apache/tomcat/tomcat/9.0.98/tomcat-9.0.98.zip
unzip -q /tmp/oscar-tomcat/tomcat.zip -d /tmp/oscar-tomcat
export TOMCAT_HOME=/tmp/oscar-tomcat/apache-tomcat-9.0.98
# Opcional si el original no está al lado de Proyecto Editado:
# export PROYECTO_ORIGINAL=/ruta/a/Proyecto\ Original
TZ=UTC python3 compilacion-maven/src/test/python/verificar_original_aislado.py
TZ=America/Mexico_City python3 compilacion-maven/src/test/python/verificar_original_aislado.py
```

El script original emite observaciones JSON; hay que revisarlas, pues no convierte por sí solo cada diferencia en fallo. Los campos `muestra_error` y `mensaje_visible` buscan el marcador HTML `mensajes` y se complementaron con la revisión de las vistas originales. Los scripts crean servidores y bases temporales escuchando solo en loopback; la autenticación `trust` se limita al clúster desechable. No deben ejecutarse contra datos de producción. Ejecutar las pruebas de forma secuencial: un arranque paralelo de GlassFish falló al intentar enlazar un puerto durante esta verificación; el ensayo secuencial terminó correctamente. Las comprobaciones HTTP son independientes de `mvn verify`.
