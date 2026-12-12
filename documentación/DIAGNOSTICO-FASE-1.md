# Diagnóstico de migración: proyecto SOFT W-LEARN

- **Fecha:** 11 de diciembre de 2026.
- **Estado:** borrador para revisión, previo a la migración.
- **Proyecto analizado:** `Proyecto Editado/proyectoUII` y sus scripts.
- **Referencia:** enunciado original de 2012 y actividad actual de migración a Java 17 y Jakarta EE.

## 1. Alcance y metodología

Se revisaron las fuentes Java, los 16 XHTML de `web/`, las plantillas, los descriptores, la configuración NetBeans/Ant, los scripts SQL y los metadatos de los JAR históricos disponibles en `build/`. También se consultó documentación oficial de GlassFish, Jakarta Faces, CDI y Jakarta Tags. `Proyecto Original` se mantiene como referencia y no se modifica.

**Límite de la revisión:** este informe se basa en inspección estática. No se compiló, desplegó ni ejecutó la aplicación ni se corrieron los scripts. Por tanto, las rutas, validaciones, comportamiento visual, protección de operaciones y compatibilidad deben confirmarse mediante pruebas. Cuando se describen correcciones, son propuestas y aún no se han aplicado.

El PDF de 2012 exige un catálogo de consulta pública, login y alta, modificación y baja **lógica** del producto principal por un administrador autenticado. La actividad actual añade migración a Java 17/Jakarta, pruebas, una funcionalidad nueva y documentación. Los plazos del PDF pertenecen a 2012; debe seguirse el calendario y la rúbrica de la actividad actual.

## 2. Situación general y decisiones de destino

| Elemento | Evidencia actual | Propuesta o comprobación |
| --- | --- | --- |
| Java | `javac.source=1.6` y `javac.target=1.6` en [`project.properties`](../proyectoUII/nbproject/project.properties). | Compilar con `--release 17`, sin afirmar compatibilidad hasta ejecutar pruebas. |
| Proyecto y servidor | Proyecto NetBeans/Ant; `j2ee.server.type=Tomcat` y referencias a librerías locales del IDE. | Preparar compilación reproducible de un WAR y despliegue en GlassFish. Maven es una propuesta que se decidirá durante la migración. |
| JSF | La configuración referencia `libs.jsf20`; el manifiesto del JAR generado `build/web/WEB-INF/lib/jsf-impl.jar` identifica Mojarra 2.1.1-FCS. | Usar la implementación Jakarta Faces del servidor y excluir JAR `javax` antiguos del nuevo WAR. La diferencia entre el nombre configurado y el JAR generado requiere comprobación del entorno original. |
| JSTL | `libs.jstl11`; el manifiesto de `build/.../jstl.jar` indica implementación 1.1.2. | Revisar la compatibilidad de las etiquetas usadas y la disponibilidad de Jakarta Tags/Facelets en el perfil seleccionado. |
| PostgreSQL | El directorio generado contiene `postgresql-9.1-901.jdbc4.jar`; los scripts definen tablas y datos PostgreSQL. | Elegir una versión del controlador compatible con Java 17 y la versión real de PostgreSQL. |
| Compilados previos | `build/` incluye clases y bibliotecas; `dist/` contiene un WAR histórico. Ambos están ignorados por Git. | Conservarlos como referencia local. Un clon limpio no incluye esos artefactos y aún no tiene una compilación moderna reproducible. |
| Pruebas | No se identificó una suite de pruebas en la fuente revisada ni se ejecutaron pruebas en esta fase. | Preparar pruebas unitarias y de integración y documentar la línea base ejecutada. |

### 2.1 Java 17 frente a la versión más reciente de GlassFish

Según la [página oficial de descargas de GlassFish](https://glassfish.org/download.html), consultada para este informe, GlassFish **7.1.1** está probado con Java 17, mientras que GlassFish **8.0.5** requiere Java 21 o superior. Ambas exigencias no pueden cumplirse haciendo funcionar GlassFish 8 sobre Java 17.

**Propuesta pendiente de confirmación docente:** compilar con `--release 17`, probar en GlassFish 7.1.1 con Java 17 y probar ese mismo WAR en GlassFish 8.0.5 con Java 21. La segunda compatibilidad requiere pruebas reales; no se deduce únicamente del nivel de compilación.

## 3. API y managed beans

### 3.1 Paquetes afectados

Se encontraron `javax.faces.*` en beans y validadores, y `javax.servlet.*` en el filtro y el manejo de sesión. Deben migrarse a las API Jakarta correspondientes. Los ámbitos y `@ManagedBean` de `javax.faces.bean` requieren una sustitución funcional por CDI: no basta con renombrar el paquete. Jakarta Faces 4 elimina los managed beans nativos ([documentación oficial](https://jakarta.ee/specifications/faces/4.0/)).

No debe reemplazarse `javax` de manera global: algunas API Java SE conservan ese prefijo. En particular, Java JDBC usa `java.sql` y no se convierte en `jakarta.sql`.

### 3.2 Propuesta por bean y conservación de nombres EL

Los cuatro archivos están en [`src/java/modelo/jbs/`](../proyectoUII/src/java/modelo/jbs/). La propuesta conserva explícitamente el nombre que usan las expresiones en XHTML mediante `@Named("nombreExistente")` y emplea ámbitos de `jakarta.enterprise.context`.

| Clase y archivo | Situación actual | Cambio propuesto | Nombres/expresiones que deben seguir resolviendo | Prueba principal |
| --- | --- | --- | --- | --- |
| [`ConsultaArticulos`](../proyectoUII/src/java/modelo/jbs/ConsultaArticulos.java) | `@ManagedBean(name="oConsArticulos")`, ámbito de petición; `getLista()` consulta artículos. | `@Named("oConsArticulos")` y `@RequestScoped` CDI, al menos durante la migración. | `#{oConsArticulos.lista}` en el catálogo. | Catálogo público con cero, uno y varios artículos; comprobar errores de base de datos. |
| [`LoginJB`](../proyectoUII/src/java/modelo/jbs/LoginJB.java) | `@ManagedBean(name="oLogin")`, petición; crea manualmente un `Identificado`, lo coloca en `HttpSession` e invalida la sesión al salir. | `@Named("oLogin")` y petición CDI; inyectar el estado de sesión administrado por CDI. Mantener acciones y propiedades públicas necesarias. | `#{oLogin.cve}`, `#{oLogin.pwd}`, `#{oLogin.login}` y `#{oLogin.logout}`. | Login válido e inválido, cierre, expiración y dos navegadores con sesiones independientes. |
| [`Identificado`](../proyectoUII/src/java/modelo/jbs/Identificado.java) | `@ManagedBean(name="oIdentificado")`, sesión; conserva un `Usuario` y decide si es cliente o administrador según su tipo de clase. | `@Named("oIdentificado")` y `@SessionScoped` CDI; una única instancia contextual inyectada. Revisar que el estado y las dependencias cumplan la pasivación/serialización exigida. | `oIdentificado.identificado`, `.cliente`, `.administrador` y `.usuario.clave`, con la sintaxis EL existente en cada vista. | Estado coherente después de login/logout y aislamiento entre sesiones; verificar roles. |
| [`EdicionArticulo`](../proyectoUII/src/java/modelo/jbs/EdicionArticulo.java) | `@ManagedBean(name="oEdicion")`, sesión; almacena operación, clave y objeto `Articulo`. | `@Named("oEdicion")` y sesión CDI inicialmente para conservar el flujo. Evaluar otro ámbito solo después de probar navegación y múltiples pestañas. Revisar serialización de `Articulo` y campos asociados. | `#{oEdicion.ope}`, `.claveArticulo`, `.articulo`, `.descOpe` y `.almacena`. | Alta, modificación, baja, navegación, cancelación y dos pestañas. |

`@Named` mantiene el identificador EL, pero no garantiza por sí solo que el ciclo de vida, las propiedades o la sesión se comporten igual. En particular, el atributo HTTP creado manualmente como `oIdentificado` no debe confundirse con una instancia contextual CDI. Habrá que adaptar también el filtro que hoy lee ese atributo y probar la solución elegida en el servidor.

Los beans de sesión implementan `Serializable`, pero contienen objetos `Usuario`/`Articulo` y, potencialmente, referencias de acceso a datos. Es necesario revisar el grafo de estado, `transient` donde corresponda y comportamiento de pasivación; no se ha demostrado que el estado actual sea serializable.

## 4. Descriptores y configuración

### 4.1 `web.xml`

[`web/WEB-INF/web.xml`](../proyectoUII/web/WEB-INF/web.xml) declara:

- Esquema Java EE/Servlet 3.0.
- `javax.faces.PROJECT_STAGE=Development`.
- Servlet `javax.faces.webapp.FacesServlet` y mapeo `/faces/*`.
- Tiempo de sesión de 30 minutos.
- Página de bienvenida `faces/index.xhtml`.
- Ninguna declaración de filtro ni mapeo de `FiltroAcceso`.

**Migración propuesta:** adoptar el esquema y nombres de Jakarta adecuados al servidor objetivo; cambiar el servlet y parámetro de Faces a sus nombres Jakarta; conservar inicialmente `/faces/*`, bienvenida y tiempo de sesión. Revisar si `Development` es apropiado para cada entorno y probar las URL y el manejo de sesión. No se debe asumir que la configuración visual restringe por sí sola las operaciones.

### 4.2 `context.xml`

[`web/META-INF/context.xml`](../proyectoUII/web/META-INF/context.xml) usa `<Context antiJARLocking="true" path="/proyectoUII"/>`, configuración específica de Tomcat. GlassFish no debe depender de ella. Hay que decidir cómo fijar el contexto en el despliegue y verificar la URL resultante; conservar el archivo como referencia hasta resolverlo.

### 4.3 `faces-config.xml` y `beans.xml`

En la fuente del proyecto no se encontró ninguno de los dos archivos, excluyendo `build/` y `dist/` de la búsqueda.

- **`faces-config.xml`:** no se propone crearlo por defecto. Las rutas y anotaciones actuales deben revisarse; se añadirá solamente si la solución necesita reglas u otra configuración explícita que lo justifique. Faces puede activarse sin ese archivo cuando se cumplen las condiciones de despliegue apropiadas ([API oficial](https://jakarta.ee/specifications/faces/4.0/apidocs/jakarta/faces/annotation/FacesConfig.html)).
- **`beans.xml`:** no es obligatorio en todos los archivos de beans CDI Full; el descubrimiento implícito depende de las anotaciones y de las condiciones del despliegue. Para que el comportamiento sea explícito y portable, se propone evaluar un `WEB-INF/beans.xml` Jakarta con descubrimiento `annotated`, sin duplicarlo en otra ubicación. Confirmar descubrimiento e inyección en GlassFish. La [especificación CDI 4.0](https://jakarta.ee/specifications/cdi/4.0/jakarta-cdi-spec-4.0.html) distingue archivos implícitos y explícitos.

## 5. Inventario completo de vistas XHTML

Rutas relativas a `proyectoUII/web/`. Las observaciones indican lo que aparece en el código, no que la pantalla se haya ejecutado correctamente.

| Archivo | Función o contenido observado | Dependencias y revisión necesaria |
| --- | --- | --- |
| [`index.xhtml`](../proyectoUII/web/index.xhtml) | Página de inicio; usa `plantillaIndex.xhtml`. | Conservar composición, contenido, recursos y navegación. |
| [`login.xhtml`](../proyectoUII/web/login.xhtml) | Formulario de acceso; usa `plantilla.xhtml`. | `oLogin`, `oIdentificado`, JSTL, validadores propios y de longitud. Probar mensajes, login y estado previo. |
| [`consultarCatalogo.xhtml`](../proyectoUII/web/consultarCatalogo.xhtml) | Catálogo enlazado desde el menú. | `oConsArticulos`, `oIdentificado` y `oEdicion`; `h:dataTable`, JSTL, conversores y acciones de edición. Es candidato principal para la futura extensión. |
| [`consultarCatalogo_1.xhtml`](../proyectoUII/web/consultarCatalogo_1.xhtml) | Variante con contenido de catálogo y formulario HTML que apunta a `compraRealizada.html`. | Distinta del catálogo principal. No se encontró ese destino en `web/`; verificar si se usa y si es un prototipo. |
| [`consultarCatalogo_2.xhtml`](../proyectoUII/web/consultarCatalogo_2.xhtml) | Otra variante con tabla, JSTL y opciones de usuario. | Apunta a `usuarioEdicion` y usa `oEdicion.cveArticulo`, mientras el bean expone `claveArticulo`. No se encontró la vista de destino; comprobar si está en uso antes de modificarla. |
| [`articuloEdicion.xhtml`](../proyectoUII/web/articuloEdicion.xhtml) | Formularios condicionales de insertar, modificar y dar de baja. | `oEdicion`, `oIdentificado`, JSTL, validación de fecha y conversores; revisar autorización en servidor y diferencias de patrones de fecha. |
| [`registrarCliente.xhtml`](../proyectoUII/web/registrarCliente.xhtml) | Formulario de cliente con JavaScript y acción `clienteRegistrado`. | En los controles revisados no se observan enlaces `value` a un bean y no se encontró una vista con ese nombre; el menú de registro está comentado. No asumir que el registro está terminado. |
| [`templates/plantilla.xhtml`](../proyectoUII/web/WEB-INF/facelets/templates/plantilla.xhtml) | Plantilla general con área `cuerpo`. | Incluye encabezado, menú, lateral derecho, parte inferior y pie; carga CSS. Probar rutas y estructura. |
| [`templates/plantillaIndex.xhtml`](../proyectoUII/web/WEB-INF/facelets/templates/plantillaIndex.xhtml) | Plantilla de inicio. | Incluye encabezado, menú, `top`, parte inferior y pie; probar CSS e imágenes. |
| [`templates/encabezado.xhtml`](../proyectoUII/web/WEB-INF/facelets/templates/encabezado.xhtml) | Marca y encabezado. | Verificar composición y renderizado. |
| [`templates/menu.xhtml`](../proyectoUII/web/WEB-INF/facelets/templates/menu.xhtml) | Enlaces a inicio, catálogo y login; salida y bienvenida según sesión. | `oLogin`, `oIdentificado` y JSTL; contiene opciones de registro/perfil comentadas. |
| [`templates/right.xhtml`](../proyectoUII/web/WEB-INF/facelets/templates/right.xhtml) | Columna lateral informativa. | La inclusión del fragmento `login.xhtml` está comentada; revisar imágenes y enlaces. |
| [`templates/top.xhtml`](../proyectoUII/web/WEB-INF/facelets/templates/top.xhtml) | Área superior de la página de inicio. | Revisar imágenes, estilos y presentación. |
| [`templates/bottom.xhtml`](../proyectoUII/web/WEB-INF/facelets/templates/bottom.xhtml) | Sección inferior con información y servicios. | Revisar recursos, enlaces y composición. |
| [`templates/pie.xhtml`](../proyectoUII/web/WEB-INF/facelets/templates/pie.xhtml) | Pie con atribución y aviso. | Conservar y verificar atribución. |
| [`templates/login.xhtml`](../proyectoUII/web/WEB-INF/facelets/templates/login.xhtml) | Fragmento de login alternativo. | Usa `oLogin`, `oIdentificado`, JSTL y longitud; su inclusión en `right.xhtml` está comentada. No confundir con la vista `web/login.xhtml`. |

Las tres variantes de catálogo tienen contenido distinto; no hay base suficiente para eliminarlas ni para afirmar que todas son flujos funcionales. Se debe comprobar la navegación real y el uso de recursos antes de decidir su tratamiento.

## 6. Facelets, JSTL, validadores y conversores

### 6.1 Espacios de nombres y etiquetas

Las vistas usan espacios de nombres antiguos como `http://java.sun.com/jsf/html`, `.../jsf/core`, `.../jsf/facelets` y `http://java.sun.com/jsp/jstl/core`. La propuesta para Faces 4 es revisar el uso de `jakarta.faces.html`, `jakarta.faces.core`, `jakarta.faces.facelets` y `jakarta.tags.core`, según corresponda. Los identificadores anteriores tienen compatibilidad en Faces 4, por lo que el cambio debe comprobarse y no tratarse como sustitución ciega. Véanse el [tutorial oficial de Facelets](https://jakarta.ee/learn/docs/jakartaee-tutorial/current/web/faces-facelets/faces-facelets.html) y [Jakarta Tags 3.0](https://jakarta.ee/specifications/tags/3.0/).

Se encontraron `c:choose`, `c:when`, `c:otherwise`, `c:if` y, en la variante `_2`, `c:set`. Se combinan expresiones `${...}` y `#{...}` con componentes JSF. Las etiquetas JSTL pueden participar al construir la vista y los componentes JSF en fases posteriores; deben probarse postbacks, estado de sesión y botones tras la migración. Confirmar la disponibilidad de las etiquetas Facelets necesarias en el servidor elegido antes de añadir librerías duplicadas.

### 6.2 Validadores

| Validador | Uso observado | Comprobación necesaria |
| --- | --- | --- |
| [`ValidarUsuarioNombre`](../proyectoUII/src/java/modelo/validadores/ValidarUsuarioNombre.java) | `login.xhtml`, ID `modelo.ValidarUsuarioNombre`; expresión alfanumérica de 3 a 20 caracteres. | Conservar el ID al migrar a `jakarta.faces.validator`; probar límites y mensajes. |
| [`ValidarUsuarioPsswd`](../proyectoUII/src/java/modelo/validadores/ValidarUsuarioPsswd.java) | `login.xhtml`, ID `modelo.ValidarUsuarioPsswd`; alfanumérico de 6 a 12 caracteres. | Conservar ID; probar valores y mensajes. El cambio futuro de política de contraseñas sería una decisión funcional separada. |
| [`ValidarFechaSalida`](../proyectoUII/src/java/modelo/validadores/ValidarFechaSalida.java) | Formulario de modificación, ID `modelo.ValidarFechaSalida`. | Actualmente formatea un `Date` y comprueba el formato resultante; estudiar su utilidad real después de la conversión y probar fechas inválidas. |
| `f:validateLength` y `required` | Login principal y fragmento alternativo; campos obligatorios en edición. | Verificar límites, mensajes y comportamiento por postback. |

### 6.3 Conversores

- `f:convertNumber` aparece en precio del catálogo y de modificación. Comprobar moneda, decimales, separadores y configuración regional.
- `f:convertDateTime` usa `yyy-MM-dd` en catálogo/modificación y `YYYY-MM-dd` en otros campos de edición. `YYYY` representa año basado en semana y puede diferir del año calendario cerca de fin de año; comprobar los resultados antes de corregirlos.
- `Articulo.modificar()` suma un día a la fecha antes de construir el `UPDATE`. Es un comportamiento observado en código, no se ha determinado su resultado real por zona horaria ni si es intencional. Probar y documentar cualquier corrección.

## 7. Riesgos y acciones priorizadas

| Prioridad | Riesgo y evidencia | Impacto / acción propuesta |
| --- | --- | --- |
| Crítica | Bibliotecas `javax` y Java 1.6; dependencia de librerías locales de NetBeans. | No hay evidencia de compilación limpia con Java 17. Identificar versiones, reemplazar dependencias incompatibles y evitar duplicar las implementaciones suministradas por el servidor. |
| Crítica | GlassFish 8 exige Java 21; Java 17 es requisito del ejercicio. | Acordar la combinación de servidores con el docente y verificar ambos entornos por separado. |
| Alta | [`AccesoDatos`](../proyectoUII/src/java/modelo/AccesoDatos.java) contiene conexión y credenciales heredadas; scripts incluyen credenciales de prueba en texto plano. | Externalizar configuración y usar una base aislada. Las credenciales históricas ya forman parte de la línea base Git y deben considerarse no aptas para producción; las reglas de `.gitignore` no las eliminan del historial. |
| Alta | `Usuario`, `Cliente` y `Articulo` concatenan valores dentro de SQL; `AccesoDatos` usa `Statement`. | Riesgo de inyección y fallos con comillas. Planear `PreparedStatement` y comprobar equivalencia funcional. |
| Alta | `LoginJB` construye `Identificado` y lo almacena manualmente en sesión. | CDI y el filtro podrían operar sobre estados distintos si se migra mecánicamente. Inyectar una fuente de estado y probar sesiones separadas. |
| Alta | `FiltroAcceso` no está declarado en `web.xml` ni anotado con `@WebFilter`; su código solo comprueba que exista un atributo de sesión, no que el usuario sea administrador. | Confirmar acceso real y exigir autorización en servidor para alta, cambios y baja. Registrar como corrección cualquier cambio frente a una línea base insegura. |
| Alta | `Articulo.modificar()` suma un día; patrones `yyy` y `YYYY` difieren. | Riesgo de cambios de fecha y errores de fin de año. Capturar comportamiento, probar zonas horarias y documentar la decisión. |
| Alta | `llenado.sql` se identificó como ISO-8859-1; el registro de cliente usa una clave distinta de las insertadas en `usuario`, aunque hay una clave foránea. La fecha de un artículo contiene el año 1012. | Ejecutar solo en base desechable; verificar codificación e integridad. La creación de base con LATIN1 aparece comentada en el script, no se ejecuta automáticamente. No alterar datos históricos sin registrar correcciones. |
| Media | `build/` y `dist/` parecen proyecto fuente pero son salidas; los JAR antiguos se encuentran en `build/` y están excluidos de Git. | Evitar dependencia accidental de artefactos locales; conservar referencia y documentar la reproducción del entorno antiguo. |
| Media | Hay vistas alternativas y registro de cliente con destinos o vinculaciones no demostrados. | Clasificar como no verificados; probar navegación y decidir alcance con el docente, sin prometer que la compra o el registro funcionan. |
| Media | `EdicionArticulo` guarda estado en sesión y el objeto de sesión contiene datos no comprobados para serialización. | Probar dos pestañas, concurrencia y pasivación; preservar el ámbito inicial hasta medir impacto. |
| Media | `AccesoDatos` usa `Class.newInstance()` y `finalize()`, y administra recursos manualmente. | Revisar compatibilidad y cierre de conexión/sentencias con pruebas, sin hacer una reescritura funcional no justificada. |
| Media | JSTL y JSF aparecen combinados, con EL inmediata y diferida, identificadores dinámicos y condiciones por sesión. | Probar el árbol de componentes, formularios y postbacks en la versión Jakarta elegida. |

## 8. Plan de migración y pruebas por prioridad

Las horas son rangos orientativos de trabajo efectivo; dependen de poder reproducir el entorno antiguo, de la base de datos disponible y de la decisión docente. Algunas pruebas y documentación se realizan junto con la implementación.

| Orden | Trabajo | Esfuerzo estimado | Criterio de salida |
| --- | --- | ---: | --- |
| 1 | Acordar combinación Java/GlassFish y preparar base aislada y datos de prueba. | 4–8 h | Versiones acordadas, scripts y errores conocidos documentados. |
| 2 | Intentar ejecutar el original y registrar capturas, pasos y resultados. | 6–12 h | Línea base ejecutada o limitaciones detalladas. |
| 3 | Preparar compilación reproducible para `release 17` y dependencias compatibles. | 4–7 h | WAR construible desde el código migrado, sin JAR `javax` duplicados. |
| 4 | Migrar API, cuatro beans a CDI, descriptores, validadores y 16 XHTML. | 12–20 h | Compilación y resolución correcta de nombres EL. |
| 5 | Adaptar JDBC, configuración y autorización administrativa. | 8–14 h | Consultas y permisos probados en base aislada; diferencias justificadas. |
| 6 | Desplegar en GlassFish 7.1.1/Java 17 y comparar flujos; probar GlassFish 8/Java 21 si se acuerda. | 8–16 h | Matriz de regresión y resultados de ambos entornos identificados. |
| 7 | Añadir filtrado y paginación, si se confirma esta funcionalidad. | 10–16 h | Criterios de aceptación y pruebas aprobadas. |
| 8 | Completar pruebas, informe PDF, README, changelog y presentación. | 12–20 h | Entregables reproducibles y revisados. |
| | **Total orientativo** | **64–113 h** | No incluye bloqueos externos o cambios de alcance. |

### 8.1 Matriz mínima de regresión

| Caso | Resultado a comprobar |
| --- | --- |
| Inicio y catálogo sin sesión | Carga de plantilla, imágenes, CSS y artículos activos. |
| Login válido e inválido | Usuario correcto, errores claros y separación de roles. |
| Inicio/cierre y dos sesiones | Estado aislado; logout invalida sesión. |
| Alta y modificación | Solo administrador; campos, validación, precio y fecha conservados según la línea base acordada. |
| Baja lógica | El producto queda en la base con su marca de baja y no aparece en el catálogo. |
| Acceso directo y peticiones sin permisos | Visitantes y clientes no pueden ejecutar operaciones administrativas; catálogo sigue público. |
| Fechas, conversores y validadores | Casos vacíos, inválidos, fin de año y separadores numéricos. |
| Consultas de datos | Acentos, apóstrofos, errores de conexión y cierre de recursos. |
| Vistas alternativas y cliente | Determinar si realmente forman parte del alcance funcional. |
| Dos pestañas | Confirmar que el estado de edición de sesión no cruza operaciones. |

## 9. Fuentes oficiales

1. [Descargas de Eclipse GlassFish](https://glassfish.org/download.html): versiones de GlassFish y Java soportado.
2. [Jakarta Faces 4.0](https://jakarta.ee/specifications/faces/4.0/): especificación y cambios de Faces.
3. [CDI 4.0](https://jakarta.ee/specifications/cdi/4.0/jakarta-cdi-spec-4.0.html): ámbitos, descubrimiento y archivos de beans.
4. [Tutorial de Facelets](https://jakarta.ee/learn/docs/jakartaee-tutorial/current/web/faces-facelets/faces-facelets.html): plantillas y bibliotecas de etiquetas.
5. [Jakarta Standard Tag Library 3.0](https://jakarta.ee/specifications/tags/3.0/): Jakarta Tags para Jakarta EE 10.

La versión y disponibilidad de las herramientas deben verificarse nuevamente al realizar la migración y la entrega.
