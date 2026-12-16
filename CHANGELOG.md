# Registro de cambios

## Arranque local persistente

- Se añadieron los perfiles Maven `iniciar` y `detener` para desplegar el WAR en un dominio local dedicado de GlassFish 8 con Java 21.
- La configuración y la contraseña JDBC se guardan fuera del repositorio. El arranque reutiliza la instancia PostgreSQL existente sin crear, reiniciar ni eliminar sus datos.
- Se retiraron las verificaciones en Python a petición del usuario. Se conservaron las pruebas JUnit y se añadió una integración Java optativa y de solo lectura para JDBC, inicio, catálogo y acceso anónimo. Esta integración no cubre todavía los antiguos casos completos de login, sesiones y CRUD.
- Se comprobaron parada y arranque con PostgreSQL previamente detenido: la base mantuvo los 13 artículos y el mismo contenido. El cierre de GlassFish registró una excepción JMX aunque la parada y el reinicio finalizaron correctamente; queda por investigar.
