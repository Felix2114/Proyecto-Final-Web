# Migración inicial de las API web

## Cambios realizados

- Los imports de Faces y Servlet usados por la aplicación pasaron de `javax.faces.*` y `javax.servlet.*` a `jakarta.faces.*` y `jakarta.servlet.*`. No se hizo una sustitución global de `javax`: las API de Java SE que conservan ese prefijo no requieren ese cambio.
- `ValidarFechaSalida`, `ValidarUsuarioNombre` y `ValidarUsuarioPsswd` utilizan la API de validadores de Jakarta Faces y mantienen, respectivamente, los identificadores `modelo.ValidarFechaSalida`, `modelo.ValidarUsuarioNombre` y `modelo.ValidarUsuarioPsswd`, tal como los invocan las vistas. Se conservaron sus reglas y mensajes; la comprobación de fecha sigue revisando el formato de una fecha ya convertida y no demuestra que detecte todas las fechas inválidas.
- Como Faces 4 ya no proporciona los managed beans de Faces, las cuatro clases pasaron a CDI con los nombres EL existentes: `oConsArticulos` y `oLogin` en petición, `oIdentificado` y `oEdicion` en sesión. Se añadió `WEB-INF/beans.xml` con descubrimiento `annotated`.
- El login actualiza el bean de sesión `Identificado` inyectado por CDI, en vez de crear otra instancia y guardarla manualmente como atributo HTTP. El cierre de sesión sigue invalidando la sesión. Para permitir la serialización del estado se hicieron serializables `Usuario` y `Articulo`; los campos de acceso a datos de `Usuario`, `Cliente` y `Articulo` son `transient`, de modo que no se intenta serializar una conexión JDBC. Las pruebas comprueban copias serializadas, no la pasivación real del servidor.
- `FiltroAcceso` usa Servlet Jakarta y el bean CDI de sesión. Si se registra en una etapa posterior, comprueba el estado de identificación sin crear una sesión solo para efectuar la consulta. **El filtro no está registrado ni mapeado** en `web.xml`: esta etapa no demuestra protección de rutas ni autorización por roles. La redirección histórica se conserva y deberá verificarse al definir su mapeo.
- `web.xml` usa el esquema Servlet 6.0, `jakarta.faces.webapp.FacesServlet` y `jakarta.faces.PROJECT_STAGE`. Se conservan el mapeo `/faces/*`, la página inicial, la duración de sesión y el valor `Development` para la revisión posterior. No se añadió `faces-config.xml` porque esta etapa no lo requiere para el despliegue comprobado.

## Compilación y pruebas realizadas

Con OpenJDK 17.0.21 y Maven 3.8.7 se ejecutó desde `compilacion-maven/`:

```bash
mvn clean verify
```

Se compilaron las 14 clases con `--release 17`, se generó `target/proyectoUII.war` y pasaron diez pruebas unitarias: cuatro de identificadores y reglas de validadores, tres de comportamiento aislado del filtro y tres de serialización de sesión. Las pruebas del filtro usan Mockito; no prueban el filtro registrado en un servidor. Failsafe está configurado, pero no hay pruebas de integración automatizadas en el repositorio para esta etapa.

El WAR se desplegó en una instancia temporal de **Eclipse GlassFish Embedded Web 7.1.1**, con Java 17 y sin listener HTTP; después se apagó el servidor. El servidor inició Weld y Mojarra y comunicó un despliegue satisfactorio, aunque registró mensajes de nivel `SEVERE` al intentar añadir sondas HTTP con los listeners deshabilitados. Esta comprobación no ejercitó las pantallas ni conexiones de datos. GlassFish 7.1.1 corresponde a Jakarta EE 10 y está probado con Java 17 según sus [descargas oficiales](https://glassfish.org/download_gf7.html).

## Pendientes y límites

- La aplicación todavía tiene la URL y credenciales históricas de PostgreSQL en `AccesoDatos.java`; aún no se ha conectado a la base aislada de pruebas. El código construye SQL por concatenación. No se probaron autenticación real ni operaciones CRUD.
- Falta probar en un servidor con HTTP los nombres EL, las vistas, los validadores por postback, los flujos de sesión, el catálogo y la equivalencia de comportamiento; también se deben comprobar dos sesiones independientes y la pasivación de CDI.
- Falta decidir y probar el registro del filtro, la protección de acciones en el servidor y los roles. Ocultar componentes de la interfaz no garantiza autorización.
- Quedan por revisar los espacios de nombres de Facelets/JSTL, el `context.xml` de Tomcat, las fechas y los recursos. No se han probado GlassFish 8 ni el despliegue desde NetBeans.
- La compilación aún muestra advertencias heredadas por constructores obsoletos de tipos envolventes y operaciones sin comprobación en `AccesoDatos.java`; no se modificó esa lógica en esta etapa.
