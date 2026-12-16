# Proyecto Final Web

Proyecto web heredado de catálogo de software, desarrollado con JavaServer Faces y PostgreSQL. Esta versión constituye el punto de partida para su diagnóstico y posterior migración a Java 17 y Jakarta EE.

## Contenido

- `proyectoUII/`: código Java, vistas, recursos y configuración original de NetBeans y Ant.
- `compilacion-maven/`: configuración Maven del WAR y pruebas Java, con fuentes y vistas en `proyectoUII/`.
- `documentación/`: PDF del diagnóstico del proyecto.
- `script/`: scripts históricos de creación y llenado de la base de datos.
- `script/pruebas/`: scripts UTF-8 para una base aislada PostgreSQL 16.
- `imagenes/`: imágenes de los diagramas originales.
- `VP/`: proyecto original de Visual Paradigm y revisiones históricas.

## Datos y configuración históricos

Los scripts y el código incluyen usuarios y contraseñas heredados de ejemplo. Deben usarse únicamente en un entorno local y aislado de pruebas; **no son credenciales aptas para producción**. La configuración de conexión y el manejo de contraseñas se revisarán durante la migración. No se deben añadir credenciales reales ni archivos de configuración privados al repositorio.

Las carpetas generadas `proyectoUII/build/`, `proyectoUII/dist/` y `compilacion-maven/target/` no se versionan. La copia recibida de `build/` contiene bibliotecas antiguas y `dist/` contiene un WAR histórico; un clon no incluye esos artefactos.

Para compilar con JDK 17 y ejecutar las pruebas Java, entra en `compilacion-maven/` y ejecuta `mvn clean verify`. El WAR se genera en `compilacion-maven/target/proyectoUII.war`. La compilación y el despliegue inicial no demuestran que todos los flujos funcionen.

## CDI y base de pruebas

Los beans CDI conservan los nombres usados por las vistas: `oConsArticulos` y `oLogin` tienen ámbito de petición; `oIdentificado` y `oEdicion`, de sesión. El login modifica la instancia CDI de `oIdentificado`; al cerrar sesión se invalida la sesión HTTP. Las clases de datos relacionadas son serializables y no serializan sus objetos de acceso a datos.

Para configurar PostgreSQL fuera del código define en el entorno del servidor **las tres** variables `TIENDASW_DB_URL`, `TIENDASW_DB_USER` y `TIENDASW_DB_PASSWORD`. Por ejemplo, la URL de la base local aislada preparada para este proyecto es `jdbc:postgresql://127.0.0.1:55437/tiendasw_pruebas`. La contraseña del rol debe suministrarse localmente y mantenerse fuera del repositorio. Una configuración parcial o con valores vacíos falla; si no se define ninguna de las tres variables se conserva la conexión histórica a `localhost/tiendasw`. Para las pruebas usa siempre la configuración de una instancia aislada y no la conexión histórica.

### Prueba de sesiones en instancias temporales

Requiere Python 3, PostgreSQL 16 con `pg_config`, `initdb`, `pg_ctl` y `psql`, JDK 17 y el WAR compilado. Ejecuta como usuario normal, no como `root`. Para descargar GlassFish Embedded Web 7.1.1 a la caché Maven y ejecutar la prueba desde la raíz de `Proyecto Editado`:

```bash
export JAVA_HOME=/ruta/al/jdk-17
export PATH="$JAVA_HOME/bin:$PATH"
mvn -f compilacion-maven/pom.xml clean verify
mvn -f compilacion-maven/pom.xml org.apache.maven.plugins:maven-dependency-plugin:3.8.1:get \
  -Dartifact=org.glassfish.main.extras:glassfish-embedded-web:7.1.1 -Dtransitive=false
python3 compilacion-maven/src/test/python/verificar_cdi_aislado.py
```

Si el JAR de GlassFish está en otro lugar, proporciona su ruta mediante `GLASSFISH_EMBEDDED_JAR`. La prueba levanta un clúster PostgreSQL desechable y GlassFish en puertos locales, crea y carga una base de prueba, y elimina los datos temporales al terminar. PostgreSQL usa `trust` únicamente en esa instancia temporal, escuchando solo en `127.0.0.1`. No usa ni modifica la instancia PostgreSQL persistente.

La prueba automatiza login válido e inválido, navegación, catálogo y estado de edición, dos sesiones simultáneas, logout y rechazo de la cookie anterior. Es una comprobación HTTP separada: **no se ejecuta automáticamente con `mvn verify`**. No acredita todos los flujos CRUD ni la pasivación real de CDI. El filtro de acceso aún no está registrado; falta probar y aplicar autorización de rutas y roles.
