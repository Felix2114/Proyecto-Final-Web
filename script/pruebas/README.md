# Base de datos de pruebas

Estos archivos preparan el esquema y datos de la tienda en **PostgreSQL 16**, con codificación UTF-8. Se validaron con PostgreSQL **16.15**. Son exclusivamente para una instancia aislada de desarrollo; no deben ejecutarse en producción ni en una base con información que se quiera conservar.

Los scripts históricos [`../creacion.sql`](../creacion.sql) y [`../llenado.sql`](../llenado.sql) se conservan sin modificaciones.

## Contenido y orden

| Orden | Archivo | Función |
| --- | --- | --- |
| 1 | `01_esquema.sql` | Crea las cinco tablas, cinco claves primarias y cuatro claves foráneas del esquema original. |
| 2 | `02_datos.sql` | Carga los cuatro artículos históricos convertidos a UTF-8, nueve productos ficticios y tres cuentas de prueba. |
| 3 | `03_permisos.sql` | Concede conexión, uso del esquema y `SELECT`, `INSERT`, `UPDATE` y `DELETE` al rol local de pruebas. |
| 4 | `04_verificacion.sql` | Comprueba datos, claves y permisos; prueba inserción, modificación y baja lógica dentro de una transacción que se revierte. |
| — | `verificar_aislado.py` | Crea un clúster temporal privado, reproduce los problemas originales, ejecuta y valida los cuatro scripts, y lo detiene y elimina al finalizar. |

Cada script SQL exige una base llamada `tiendasw_pruebas` con codificación UTF-8; si la conexión apunta a otra base, se detiene. **Este control de nombre no garantiza que una instancia sea segura:** selecciona siempre un servidor aislado y una base nueva. Los scripts no crean ni borran bases o roles, no ejecutan `DROP`, y fallan si se intenta crear el esquema o cargar los mismos datos sobre una base ya preparada. No son una herramienta de reinicio destructivo.

Los privilegios de tablas reproducen los del script histórico, incluido `DELETE`. La operación funcional de borrado de artículos debe ser una **baja lógica** mediante `UPDATE`; otorgar el privilegio de borrado no demuestra ni sustituye las pruebas de autorización de la aplicación.

## Comprobación automática desechable

Desde la raíz de `Proyecto Editado`:

```bash
python3 script/pruebas/verificar_aislado.py
```

Requisitos: Python 3, `pg_config` en `PATH` y los ejecutables de servidor PostgreSQL 16 (`initdb`, `pg_ctl`, `postgres` y `psql`) en el directorio que informa `pg_config --bindir`. Ejecutar como usuario sin privilegios de superusuario del sistema; `initdb` rechaza ejecutarse como root.

El programa crea un directorio temporal privado, inicia su propio clúster sin conexiones TCP, utiliza un socket Unix restringido y lo destruye al finalizar. En esa instancia desechable se permite autenticación local `trust` **solo para la verificación**; nunca se modifica la configuración del PostgreSQL existente. La contraseña del rol PostgreSQL no es necesaria en esa instancia temporal. El programa comprueba:

1. Fallo del llenado histórico con cliente UTF-8 y fallo de clave foránea con LATIN1.
2. Que los dos teléfonos históricos caben en sus columnas.
3. Ejecución de los cuatro scripts en una base nueva.
4. Igualdad de columnas, tipos y restricciones con el esquema original.
5. Credenciales ficticias, permisos, alta, modificación y baja lógica revertida.
6. Rechazo de los scripts en una base con otro nombre y de una carga duplicada.

**El clúster temporal se elimina al terminar:** la verificación demuestra que se puede reconstruir la base, pero no deja una base persistente para que la use la aplicación.

## Crear una base que permanezca disponible

Utiliza exclusivamente una **instancia PostgreSQL 16 de pruebas aislada**, configurada y seleccionada por ti. Confirma que ni la base `tiendasw_pruebas` ni el rol `tiendasw_pruebas_app` existan en esa instancia: los roles son globales al clúster, y no se deben reutilizar ni modificar roles de otros proyectos. Si alguno ya existe, detente y utiliza otra instancia aislada; los scripts no hacen limpieza ni restablecimientos.

Selecciona de forma explícita el host o socket, el puerto y un usuario administrador con permisos para crear base y rol. Ese usuario también debe poder conceder los permisos del esquema y ejecutar `SET ROLE tiendasw_pruebas_app` durante la verificación; por ejemplo, puede ser el administrador de la instancia aislada. Sustituye los valores entre `<...>` antes de ejecutar estos comandos, desde la raíz de `Proyecto Editado`:

```bash
export PGHOST='<socket_o_host_de_la_instancia_aislada>'
export PGPORT='<puerto_de_la_instancia_aislada>'
export PGUSER='<administrador_de_la_instancia_aislada>'
export PGCLIENTENCODING=UTF8

# Solicita la contraseña del rol de prueba de forma interactiva.
createuser --login --pwprompt tiendasw_pruebas_app
createdb --encoding=UTF8 --template=template0 tiendasw_pruebas

psql -X -v ON_ERROR_STOP=1 -d tiendasw_pruebas -f script/pruebas/01_esquema.sql
psql -X -v ON_ERROR_STOP=1 -d tiendasw_pruebas -f script/pruebas/02_datos.sql
psql -X -v ON_ERROR_STOP=1 -d tiendasw_pruebas -f script/pruebas/03_permisos.sql
psql -X -v ON_ERROR_STOP=1 -d tiendasw_pruebas -f script/pruebas/04_verificacion.sql
```

Usa una contraseña exclusiva para la instancia de prueba y no la guardes en el repositorio. La autenticación del servidor, las reglas `pg_hba.conf`, el puerto y la disponibilidad de conexiones deben configurarse en esa instancia aislada. Si falla cualquier paso, revisa el error antes de continuar: por ejemplo, `createdb` puede fallar si ya existe el nombre o si la codificación no es compatible con la configuración regional. No repitas el llenado sobre una base ya cargada. Para reconstruir desde cero de forma segura, usa otra instancia de pruebas nueva o solicita al responsable de esa instancia que prepare una base vacía.

## Datos ficticios incluidos

| Uso | Usuario de la aplicación | Contraseña de la aplicación | Tipo |
| --- | --- | --- | --- |
| Administrador de prueba | `adminprueba` | `Prueba123` | 0 |
| Cliente de prueba | `cliente01` | `Prueba123` | 1 |
| Segundo cliente de prueba | `cliente02` | `Prueba123` | 1 |

Son valores públicos, ficticios y no aptos para producción. Son **cuentas de la tabla `usuario` de la aplicación**, distintas del rol PostgreSQL `tiendasw_pruebas_app` y de su contraseña elegida interactivamente. Se incluyen 13 artículos: 12 activos, uno dado de baja, uno activo sin existencias y uno activo con fecha futura. Los artículos ficticios reutilizan una imagen existente.

**Conexión de la aplicación heredada:** `AccesoDatos.java` todavía tiene una URL y credenciales fijas para otra base y otro usuario. Por seguridad, esta etapa no los cambia ni crea la base o el rol históricos en el servidor existente. La aplicación no se ha conectado a `tiendasw_pruebas`: será necesario externalizar o adaptar su configuración en una etapa posterior antes de demostrar los flujos web con esta base.

## Hallazgos y cambios respecto de los originales

- El esquema histórico crea las tablas antes de agregar las claves foráneas, por lo que ese orden funciona en PostgreSQL 16.15. El bloque que describe `CREATE DATABASE ... LATIN1` está comentado; el script no crea la base automáticamente.
- El llenado histórico está codificado en ISO-8859-1. Con el cliente en UTF-8 se reprodujo un error de secuencia de bytes. Con `PGCLIENTENCODING=LATIN1` se leen los caracteres, pero falla la inserción del cliente porque su clave no existe en `usuario`.
- Se comprobó mediante una inserción revertida que los dos teléfonos históricos tienen **10 caracteres** y caben en sus columnas `varchar(10)`. La sospecha inicial de longitud excesiva no se confirmó.
- Los cuatro productos históricos se conservaron y convirtieron a UTF-8. La fecha `1012-03-24` del producto `SW00003` se conserva como dato histórico sospechoso, sin asumir que la fecha correcta es otra.
- Los usuarios y el cliente históricos no se copiaron a la carga nueva: fueron sustituidos por dos clientes y un administrador ficticios, con claves que satisfacen la clave foránea y correos bajo `example.invalid`.
- Se añadieron nueve productos ficticios para cubrir paginación y estados del catálogo. Las contraseñas de la aplicación están en texto plano únicamente porque el esquema y login heredados funcionan así; migrarlas a almacenamiento seguro requiere un cambio posterior y pruebas.
- La validación SQL comprueba comportamiento de datos y permisos en PostgreSQL. **No** equivale a probar el login o la baja lógica desde JSF ni a verificar reglas de autorización del servidor web.

## Referencias

- [PostgreSQL 16: psql y `ON_ERROR_STOP`](https://www.postgresql.org/docs/16/app-psql.html).
- [PostgreSQL 16: codificaciones](https://www.postgresql.org/docs/16/multibyte.html).
- [PostgreSQL 16: creación de bases de datos](https://www.postgresql.org/docs/16/sql-createdatabase.html).
- [PostgreSQL 16: autenticación `trust`](https://www.postgresql.org/docs/16/auth-trust.html).
