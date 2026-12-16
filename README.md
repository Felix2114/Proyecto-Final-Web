# Proyecto Final Web

Aplicación web de catálogo, migrada a Java 17 y Jakarta Faces con PostgreSQL. Maven compila el WAR y puede iniciar una instalación local de GlassFish 8 con Java 21. La base usada por la aplicación es **persistente**: iniciar o detener la aplicación no crea, vacía ni elimina sus datos.

## Arrancar y detener

En la computadora ya configurada, abre una terminal en `Proyecto Editado` y ejecuta:

```bash
mvn -f compilacion-maven/pom.xml -P iniciar package
```

Abre [http://127.0.0.1:18080/proyecto/](http://127.0.0.1:18080/proyecto/). El comando compila el WAR para Java 17, ejecuta las pruebas Java y lo despliega en GlassFish 8. La terminal termina, pero el servidor sigue activo. Se necesita Java 17 o superior para compilar y Java 21 para el servidor.

Para detener GlassFish sin detener PostgreSQL ni borrar los datos:

```bash
mvn -f compilacion-maven/pom.xml -P detener validate
```

Los perfiles usan Bash y `asadmin` en Linux. El primero inicia PostgreSQL solo si está detenido y se configuró la ruta a una instancia **ya existente**; nunca ejecuta scripts de creación o llenado. El dominio dedicado `oscar` se crea una sola vez fuera del repositorio, escucha en la interfaz local y usa los puertos 18080 y 18048. Si cambias la configuración de conexión, detén y vuelve a iniciar GlassFish para que reciba las nuevas variables. El registro está en `~/.local/share/proyecto-oscar/domains/oscar/logs/server.log` en esta instalación.

Durante la prueba de parada, GlassFish 8.0.5 registró `NotBoundException: 127.0.0.1` al cerrar su conector JMX. La orden de parada terminó correctamente y se comprobó el arranque posterior; queda pendiente investigar ese mensaje del servidor.

## Configuración local

En esta computadora, la configuración privada está en `~/.config/proyecto-oscar/servidor.env` con permisos `600`. La base existente es `tiendasw_pruebas`, en PostgreSQL local puerto 55437; su nombre histórico no implica que sea temporal. Contiene los datos ya guardados. Las cuentas históricas `adminprueba` y `cliente01` son ficticias y su contraseña de ejemplo es `Prueba123`; no son credenciales de producción.

En otra instalación, crea ese archivo privado con las rutas y credenciales correspondientes, sin subirlo al repositorio. Ejemplo para Bash:

```bash
mkdir -p ~/.config/proyecto-oscar
chmod 700 ~/.config/proyecto-oscar
nano ~/.config/proyecto-oscar/servidor.env
chmod 600 ~/.config/proyecto-oscar/servidor.env
```

Contenido orientativo; sustituye los valores y escribe la contraseña local:

```bash
GLASSFISH_HOME='/ruta/a/glassfish8'
OSCAR_JAVA_HOME='/ruta/al/jdk-21'
OSCAR_DOMAINS="$HOME/.local/share/proyecto-oscar/domains"
OSCAR_PG_HOST='127.0.0.1'
OSCAR_PG_PORT='55437'
TIENDASW_DB_URL='jdbc:postgresql://127.0.0.1:55437/tiendasw_pruebas'
TIENDASW_DB_USER='usuario_local'
TIENDASW_DB_PASSWORD='contraseña_local'
# Opcional: permite iniciar una instancia PostgreSQL ya creada si está detenida.
OSCAR_PG_DATA='/ruta/al/directorio/de/datos'
OSCAR_PG_CTL='/ruta/a/pg_ctl'
OSCAR_PG_LOG="$HOME/.local/share/proyecto-oscar/postgresql.log"
```

`GLASSFISH_HOME` debe contener `bin/asadmin`; instala PostgreSQL y GlassFish por separado. Las variables opcionales pueden omitirse si PostgreSQL ya se inicia como servicio. Si no hay conexión, el arranque informa el problema y no crea una base nueva. `OSCAR_CONFIG` permite indicar otro archivo privado. La contraseña JDBC se entrega al proceso de GlassFish mediante variables de entorno y no se incluye en el WAR.

Para preparar una base **nueva y vacía** en otra instancia PostgreSQL 16, crea la base y el rol, y ejecuta una sola vez `script/pruebas/01_esquema.sql`, `02_datos.sql` y `03_permisos.sql` en ese orden. Ajusta el rol de esos scripts a tu entorno. Los datos son ficticios y el script de llenado no debe ejecutarse sobre una base con información que quieras conservar. Los scripts históricos en `script/` se conservan como referencia.

## Pruebas y límites

```bash
mvn -f compilacion-maven/pom.xml clean verify
```

Esta orden ejecuta las pruebas JUnit de validadores, fechas, paginación, permisos, configuración JDBC y serialización. No elimina ni necesita la base de datos. Para comprobar además la conexión y las páginas del entorno que ya está encendido, ejecuta:

```bash
( set -a; source ~/.config/proyecto-oscar/servidor.env; set +a; export OSCAR_INTEGRACION_LOCAL=1; mvn -f compilacion-maven/pom.xml verify )
```

Estas pruebas Java de integración son de solo lectura: comprueban la conexión JDBC, inicio, catálogo y denegación de edición a visitantes. Las verificaciones Python anteriores se retiraron y esta nueva comprobación no sustituye toda su cobertura de login, sesiones y CRUD. `JdbcAisladoProbe` y `CatalogoAisladoProbe` permanecen como material Java, pero no se ejecutan automáticamente. La evidencia histórica y sus límites están en `../documentación/`, fuera del repositorio.

El mismo WAR compilado con `--release 17` se probó anteriormente en GlassFish 7.1.1 con Java 17 y GlassFish 8.0.5 con Java 21. GlassFish 8 requiere [Java 21 o posterior](https://glassfish.org/download_gf8.html). El registro de clientes y la variante de compra siguen siendo prototipos; no se ha verificado NetBeans. Las contraseñas de cuentas de la aplicación siguen almacenadas en texto plano: esta instalación es para uso local y requiere una migración de autenticación antes de producción.

## Uso y estructura

El catálogo es público. Permite filtrar por nombre, marca y categoría, combinar o limpiar filtros y navegar páginas de hasta 10 productos activos. Solo un administrador autenticado puede dar de alta, modificar o dar de baja artículos; la baja es lógica. Las consultas usan parámetros JDBC y orden estable. Al cambiar los filtros se vuelve a la primera página.

- `proyectoUII/`: fuentes Java, vistas, recursos y proyecto NetBeans histórico.
- `compilacion-maven/`: configuración de compilación y pruebas Java.
- `bin/servidor-local.sh`: inicio y parada invocados por Maven.
- `script/`: scripts históricos y esquema/datos ficticios iniciales en `script/pruebas/`.
- `VP/`, `imagenes/` y `diagramas/actualizados/`: material histórico y propuestas de diagramas.
- `documentación/`: diagnóstico en PDF.

Los directorios generados `build/`, `dist/` y `target/`, así como las configuraciones privadas, no se versionan. El código usa variables JDBC, conserva CDI, el mapeo `/faces/*` y los recursos de las plantillas; `context.xml` de Tomcat se conserva como referencia y queda fuera del WAR.
