# Compilación Maven del proyecto

Esta configuración prepara un WAR para la futura aplicación Jakarta. La aplicación heredada aún usa `javax.faces.*` y `javax.servlet.*`, por lo que **la compilación real falla hasta migrar sus fuentes**. Un empaquetado con la compilación omitida no es una aplicación desplegable.

## Organización

El `pom.xml` está en esta carpeta para que el proyecto Maven tenga su propia raíz, separada de `proyectoUII/nbproject/`, que identifica el proyecto histórico de NetBeans/Ant. No se duplican las fuentes:

- Java y recursos asociados: `../proyectoUII/src/java/`.
- Vistas, plantillas, imágenes, estilos y `WEB-INF/web.xml`: `../proyectoUII/web/`.
- Pruebas Maven futuras: `src/test/java/` dentro de `compilacion-maven/`.
- Salida prevista: `target/proyectoUII.war`, generada solo cuando la compilación termine correctamente. `target/` está ignorado por Git.

Se conserva la configuración Ant como referencia; Maven no usa sus rutas de bibliotecas ni los directorios generados `build/` y `dist/`. El WAR usa las vistas existentes, incluido el descriptor y el `context.xml` histórico de Tomcat, que deberán revisarse para GlassFish.

## Requisitos y comandos

Se necesita Maven 3.8.7 o posterior y un JDK 17 o posterior configurado en `JAVA_HOME`. La versión objetivo del compilador está fijada mediante `--release 17`: compilar con un JDK posterior no equivale a probar la aplicación en una JVM 17.

Desde la raíz de `Proyecto Editado`:

```bash
cd compilacion-maven
mvn --version
mvn clean verify
```

En el estado actual, el último comando terminará con errores de compilación; no genera un WAR funcional. Una vez migradas las fuentes, `verify` compilará, ejecutará las pruebas, generará el WAR y ejecutará las pruebas de integración configuradas. Las pruebas que necesiten PostgreSQL deberán usar exclusivamente una base de pruebas aislada; este `pom.xml` no inicia ni modifica ninguna base.

En NetBeans, usa **Archivo > Abrir proyecto** y selecciona la carpeta `compilacion-maven/`, no `proyectoUII/`, para seleccionar el proyecto Maven. Configura en el IDE el JDK apropiado para ejecutar Maven y registra GlassFish por separado cuando llegue la etapa de despliegue. NetBeans 32 instalado en el entorno requiere Java 21 o superior para el propio IDE; eso es independiente del `--release 17` del proyecto. La apertura y el despliegue desde la interfaz de NetBeans siguen pendientes de comprobación: el intento automatizado de iniciar el IDE no terminó correctamente.

## Dependencias y herramientas fijadas

| Componente | Versión | Uso |
| --- | --- | --- |
| Jakarta EE Platform API | 10.0.0 | `provided`: el servidor compatible aporta las API y sus implementaciones. No se incluye en el WAR. |
| Controlador PostgreSQL JDBC | 42.7.15 | `runtime`: se incluye en el WAR para el acceso JDBC actual. La conexión y sus credenciales se configurarán en una etapa posterior. |
| JUnit Jupiter | 5.11.4 | `test`: base para las futuras pruebas Java. |
| Maven Compiler Plugin | 3.13.0 | Compilación con `--release 17` y UTF-8. |
| Maven WAR Plugin | 3.4.0 | Crea el WAR a partir de las vistas históricas. |
| Maven Surefire y Failsafe | 3.5.2 | Pruebas unitarias durante `test` y de integración durante `integration-test`/`verify`, respectivamente. |
| Maven Clean / Resources | 3.4.0 / 3.3.1 | Limpieza y copia de recursos. |

El WAR no copia `WEB-INF/lib/**` desde las vistas históricas: las bibliotecas del WAR deben declararse como dependencias Maven. De este modo no se arrastran los JAR antiguos de JSF, pero sí se incluye el controlador PostgreSQL declarado. Si más adelante se configura un controlador JDBC proporcionado por GlassFish, habrá que revisar el alcance del driver para evitar duplicados.

Surefire reconoce, entre otros, archivos `*Test.java`; Failsafe reconoce `*IT.java`. La configuración deja preparados los ejecutores, pero **todavía no incluye pruebas Java de la aplicación** ni arranca GlassFish para pruebas de integración.

## Comprobaciones realizadas

En el entorno local, con Maven 3.8.7 y OpenJDK 17.0.21:

1. Se resolvieron las dependencias y se comprobó su alcance: Jakarta `provided`, PostgreSQL `runtime` y JUnit `test`.
2. `mvn clean verify` encontró las 14 fuentes Java y ejecutó `javac` con `release 17`. Falló con 89 errores, entre ellos paquetes `javax.faces.*` y `javax.servlet.*` no encontrados; al corregirlos podrían aparecer otros errores. Las pruebas de la aplicación no llegaron a ejecutarse.
3. En una copia **temporal**, con el mismo `pom.xml`, se creó una clase Java de ejemplo y una prueba unitaria y otra de integración. `mvn verify` completó el ciclo, ejecutó ambas pruebas y produjo una clase con versión 61 (Java 17). Esto verifica la configuración Maven, no la aplicación heredada.
4. En esa copia temporal se examinó el WAR: contenía vistas, plantilla y controlador PostgreSQL; excluía la API Jakarta `provided` y un JAR JSF antiguo ficticio colocado en `WEB-INF/lib/` para la prueba. No se usó ese WAR de muestra para desplegar.

No se ha validado la ejecución de las pantallas, el login, la conexión JDBC de la aplicación ni el despliegue en GlassFish. El siguiente paso debe migrar las API y los managed beans a CDI, adaptar descriptores y vistas, y volver a ejecutar `mvn clean verify` antes de probar el servidor.

## Referencias

- [Jakarta EE 10: coordenadas de la API](https://jakarta.ee/specifications/platform/10/).
- [Apache Maven: compilación y objetivo `release`](https://maven.apache.org/guides/getting-started/maven-in-five-minutes).
- [Apache Maven WAR Plugin: opciones de empaquetado](https://maven.apache.org/plugins/maven-war-plugin/war-mojo.html).
- [Controlador PostgreSQL JDBC](https://jdbc.postgresql.org/download/).
