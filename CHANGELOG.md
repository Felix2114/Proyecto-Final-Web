# Registro de cambios

## Documentación de instalación

- Se amplió el README con versiones comprobadas, instalación para Ubuntu, preparación de PostgreSQL persistente, configuración privada, despliegue, pruebas, cuentas ficticias y fuentes oficiales.
- Se comprobó la creación del esquema, la carga inicial, los permisos y la conexión TCP en una instancia PostgreSQL independiente; la instancia se conservó detenida, sin modificar la base principal.
- Se documentó y comprobó el despliegue manual alternativo en GlassFish 7.1.1 con Java 17: inicio y catálogo respondieron correctamente en un dominio separado.

## Arranque local persistente

- Se añadieron los perfiles Maven `iniciar` y `detener` para desplegar el WAR en un dominio local dedicado de GlassFish 8 con Java 21.
- La configuración y la contraseña JDBC se guardan fuera del repositorio. El arranque reutiliza la instancia PostgreSQL existente sin crear, reiniciar ni eliminar sus datos.
- Se retiraron las verificaciones en Python a petición del usuario. Se conservaron las pruebas JUnit y se añadió una integración Java optativa y de solo lectura para JDBC, inicio, catálogo y acceso anónimo. Esta integración no cubre todavía los antiguos casos completos de login, sesiones y CRUD.
- Se comprobaron parada y arranque con PostgreSQL previamente detenido: la base mantuvo los 13 artículos y el mismo contenido. El cierre de GlassFish registró una excepción JMX aunque la parada y el reinicio finalizaron correctamente; queda por investigar.
