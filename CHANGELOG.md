# Registro de cambios

Este documento resume los cambios incorporados en la rama actual a partir del proyecto recibido en 2012. Los identificadores entre paréntesis son commits de referencia y pueden inspeccionarse con `git show <identificador>`. No se declara una versión de lanzamiento porque todavía no se ha definido una.

## Sin publicar

### Preparación del repositorio y diagnóstico

- Se estableció `Proyecto Editado/` como raíz del repositorio y se registró un punto de partida con fuentes, vistas, recursos, scripts y material de Visual Paradigm (`bfebd09`). `Proyecto Original` se conservó fuera del repositorio de trabajo.
- Se añadió `.gitignore` para excluir salidas generadas de NetBeans y Maven, configuración privada del IDE, archivos de entorno y temporales. Se conservaron los materiales históricos necesarios para revisar el proyecto.
- Se elaboró el diagnóstico de dependencias, APIs, beans, vistas, descriptores y riesgos; su PDF está en `documentación/DIAGNOSTICO-FASE-1.pdf` (`c96bdd3`, `938829e`). El diagnóstico refleja una revisión inicial y sus propuestas no deben confundirse con el estado actual.
- Se conservaron los diagramas y el proyecto Visual Paradigm históricos, y se añadieron propuestas actuales de clases, secuencias y esquema físico en `diagramas/actualizados/` (`dec3d04`). Las propuestas no se incorporaron al archivo histórico `.vpp` y requieren revisión.

### Migración de compilación y APIs

- Se agregó Maven como alternativa a la configuración heredada de NetBeans y Ant: genera `proyectoUII.war`, utiliza las carpetas originales de fuentes y vistas y compila con `--release 17` (`0dd0214`). Las API de Jakarta EE 10 se declaran como `provided`, GlassFish aporta su implementación y el controlador PostgreSQL se incluye mediante Maven. Se excluyen del WAR las bibliotecas antiguas de `WEB-INF/lib` y el `context.xml` específico de Tomcat.
- Se migraron a `jakarta.faces.*` y `jakarta.servlet.*` las API web utilizadas; se conservaron los paquetes `javax.*` que siguen perteneciendo a Java SE. Los validadores `ValidarFechaSalida`, `ValidarUsuarioNombre` y `ValidarUsuarioPsswd` conservaron los identificadores referenciados desde las vistas (`374f061`).
- En ese mismo commit se sustituyeron los managed beans de JSF por beans CDI con sus nombres de expresiones existentes: `oConsArticulos` y `oLogin` en ámbito de petición; `oIdentificado` y `oEdicion` en ámbito de sesión. La identidad se inyecta en vez de construir manualmente otro objeto para la sesión; el logout invalida la sesión HTTP. Se revisó la serialización de los objetos de sesión, sin afirmar que se haya probado la pasivación real (`374f061`, `0e804ee`).
- Se actualizó `web.xml` a Servlet 6, se conservó el mapeo `/faces/*`, la bienvenida y el tiempo de sesión de 30 minutos. Se añadió `beans.xml` con descubrimiento CDI `annotated`; no se creó `faces-config.xml`, porque no fue necesario en los flujos comprobados (`374f061`, `5aa50d6`).
- Se actualizaron vistas y plantillas a los espacios de nombres de Jakarta Faces y Jakarta Tags. Se ajustaron recursos y controles de las tablas para que las imágenes funcionen bajo el contexto de la aplicación y cada fila tenga identificadores de cliente diferenciados (`5aa50d6`).

### PostgreSQL y arranque

- Se conservaron los scripts históricos y se añadieron los scripts UTF-8 `script/pruebas/01_esquema.sql` a `04_verificacion.sql`: crean el esquema, cargan datos ficticios, conceden permisos al rol local y verifican la carga inicial (`b9fc7d9`, `a4c5c3a`). El llenado histórico ISO-8859-1 presentó un error de codificación con cliente UTF-8 y, al leerse como LATIN1, una clave foránea de cliente sin usuario correspondiente. La sospecha sobre teléfonos demasiado largos no se confirmó en la comprobación realizada.
- Se conservaron cuatro artículos históricos en la carga corregida, incluida la fecha sospechosa `1012-03-24` sin adivinar otra, y se añadieron artículos y cuentas ficticias. La carga inicial tiene 13 artículos, de los cuales 12 están activos. Estos scripts son para una base local nueva, no para ejecutar nuevamente sobre datos que se deseen conservar.
- Se actualizó el controlador PostgreSQL a la dependencia Maven 42.7.15 y se externalizaron URL, usuario y contraseña mediante `TIENDASW_DB_URL`, `TIENDASW_DB_USER` y `TIENDASW_DB_PASSWORD`. Se usa `DriverManager`, no un pool JNDI de GlassFish; el controlador se inicializa explícitamente por el problema de descubrimiento observado durante el despliegue (`975253b`, `6a66805`).
- Se reemplazaron consultas con datos externos por sentencias parametrizadas y se pasó a cerrar conexiones, sentencias y resultados con `try-with-resources`. Se retiraron `finalize()` y el uso antiguo de `Class.newInstance()`. El alta de cliente en el modelo agrupa las inserciones en una transacción; la baja de artículos continúa siendo lógica (`975253b`).
- Se añadieron los perfiles Maven `iniciar` y `detener` para compilar y desplegar en un dominio local de GlassFish 8 con Java 21. El arranque reutiliza la base PostgreSQL existente o inicia su instancia ya preparada: no ejecuta los scripts de carga ni elimina los datos. Las credenciales se guardan en un archivo privado fuera del repositorio (`4651dc8`).

### Correcciones de comportamiento y permisos

- **Autorización de artículos:** el filtro heredado no estaba registrado y la acción de guardado no comprobaba el rol. Se registró el filtro para las rutas de edición y se añadió una comprobación de administrador en el servidor antes de alta, modificación y baja. Un visitante o cliente recibe HTTP 403 en las rutas protegidas probadas; el catálogo permanece público. Se rechazan operaciones desconocidas (`052b103`). Esto corrige una debilidad heredada y no significa que se haya realizado una auditoría de seguridad completa.
- **Fechas:** se cambió el patrón `YYYY-MM-dd` a `yyyy-MM-dd`, se alineó la zona horaria del conversor con la del servidor y se eliminó la suma manual de un día al modificar. En la comparación documentada, la copia original guardó `2020-12-31` como `2021-01-01` en UTC; la migrada conservó la fecha introducida en los casos probados en UTC y Ciudad de México. Es una corrección visible frente al original, no una equivalencia universal demostrada (`5aa50d6`, `853f0e2`).
- **Inicio de sesión y edición:** se añadieron mensajes de validación y de credenciales inválidas; los fallos de conexión muestran un mensaje genérico. Al seleccionar otro artículo o comenzar un alta se limpia el estado de edición anterior para evitar reutilizar datos de otro artículo (`5aa50d6`, `6a66805`).
- **Datos:** las fechas JDBC se manejan como `DATE`, los nulos opcionales se conservan como `null` y los textos se leen sin sustituir comillas dobles por entidades HTML. Se corrigió en el modelo la sentencia de alta de cliente y su transacción; la pantalla de registro sigue siendo un prototipo (`975253b`).

### Funcionalidad nueva: filtros y paginación

- Se añadió al catálogo principal la búsqueda combinable por nombre, marca y categoría, con opción de limpiar filtros y mensaje cuando no hay resultados (`6d2e1d1`). Los filtros usan parámetros JDBC y el catálogo sigue siendo público.
- Se añadieron páginas de hasta 10 artículos, controles anterior y siguiente y un indicador de página. Se consulta solo la página solicitada y se ordena por nombre y clave para desempatar. Cambiar o limpiar filtros vuelve a la primera página; los artículos dados de baja quedan fuera de los resultados (`6d2e1d1`).
- El nuevo bean `oCatalogo` mantiene filtros y página en ámbito de vista. Al regresar de editar un artículo se abre una vista nueva con los filtros vacíos. Las variantes históricas del catálogo no incorporan esta extensión; las altas o bajas concurrentes pueden desplazar resultados entre páginas basadas en `OFFSET`.

### Pruebas y evidencias

- **Pruebas disponibles actualmente:** en la ejecución documentada el 16 de diciembre de 2026, `mvn -f compilacion-maven/pom.xml clean verify` con JDK 17 completó 34 pruebas unitarias sin fallos. Las tres pruebas de integración local se omitieron en esa ejecución por no estar activadas. Con el servidor iniciado y `OSCAR_INTEGRACION_LOCAL=1`, la ejecución posterior completó las mismas pruebas unitarias y tres pruebas Java de integración de solo lectura: JDBC, inicio y catálogo, y rechazo de edición anónima (`b22d353`, `4651dc8`, `ff33820`). Los comandos y requisitos están en [README.md](README.md).
- **Compatibilidad histórica entre servidores:** se documentó el despliegue del mismo WAR compilado con `--release 17` en GlassFish 7.1.1 con Java 17 y GlassFish 8.0.5 con Java 21. Las comprobaciones HTTP y SQL de aquella ejecución cubrieron los casos indicados de catálogo, login, administración, baja lógica, permisos, sesiones y fechas, con datos ficticios aislados (`6a66805`, `806063c`). No demuestra todos los flujos ni todos los navegadores.
- **Comparación con el original:** se comparó una copia reconstruida de las fuentes originales con la versión migrada en los casos documentados de inicio, catálogo, login, CRUD, baja lógica, sesiones, validadores, recursos y fechas (`853f0e2`, `97cbf20`). No se reprodujo necesariamente el servidor ni la base de producción de 2012; no debe interpretarse como equivalencia completa.
- **Retiro de verificaciones Python:** a solicitud del usuario se eliminaron los scripts Python que coordinaban las verificaciones aisladas (`4651dc8`). Las pruebas Java de integración actuales son de lectura y no sustituyen toda la cobertura anterior de formularios, login, sesiones y CRUD. Los probes Java antiguos permanecen en el repositorio, pero Maven no los ejecuta automáticamente.
- **Arranque y documentación:** se comprobó el inicio del PostgreSQL local existente cuando estaba detenido y su posterior despliegue; los 13 artículos conservaron el mismo contenido. En una instancia PostgreSQL independiente se ejecutaron los cuatro scripts y se verificó la conexión TCP; el despliegue manual posterior en GlassFish 7 respondió en inicio y catálogo (`4651dc8`, `ff33820`). Esa validación no equivale a instalar todos los paquetes desde cero en otra computadora.
- Las salidas detalladas de regresión y de ambas versiones de GlassFish se encuentran en la carpeta `documentación/` externa a este repositorio en el espacio de trabajo donde se realizaron; no necesariamente acompañan a un clon. El [README](README.md) describe las comprobaciones que todavía pueden repetirse con los archivos actuales.

### Limitaciones conocidas

- Las contraseñas de las cuentas de aplicación siguen almacenadas en texto plano; las cuentas incluidas son ficticias y la configuración documentada es local, no de producción. El rol de un usuario se conserva en la sesión y no se vuelve a consultar en cada petición.
- El registro de clientes y la compra son prototipos heredados. No se han acreditado como funcionalidades terminadas; tampoco se ha verificado la ejecución desde NetBeans, la pasivación CDI real, todas las zonas horarias o todas las pantallas y resoluciones.
- Al detener GlassFish 8.0.5 se registró `NotBoundException: 127.0.0.1` en el conector JMX. La parada y el reinicio probados concluyeron, pero el mensaje sigue pendiente de investigación (`4651dc8`).

### Presentación y demostración

- Se preparó una presentación editable de 12 diapositivas y una copia PDF sobre diagnóstico, migración, CDI, PostgreSQL, seguridad, filtros, pruebas y limitaciones. Incluye capturas de las evidencias registradas, sin afirmar que los prototipos de registro y compra estén terminados.
- Se añadió una guía de exposición y una demostración con datos ficticios y consulta SQL de solo lectura. La demostración propuesta crea y da de baja lógicamente un artículo; no se ejecutó ese recorrido durante la preparación de la presentación.
