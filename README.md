# Proyecto Final Web

Proyecto web heredado de catálogo de software, desarrollado con JavaServer Faces y PostgreSQL. Esta versión constituye el punto de partida para su diagnóstico y posterior migración a Java 17 y Jakarta EE.

## Contenido

- `proyectoUII/`: código Java, vistas, recursos y configuración original de NetBeans y Ant.
- `compilacion-maven/`: configuración Maven del WAR y pruebas Java, con fuentes y vistas en `proyectoUII/`.
- `documentación/`: diagnóstico y notas sobre las modificaciones del proyecto.
- `script/`: scripts históricos de creación y llenado de la base de datos.
- `script/pruebas/`: scripts UTF-8 y verificación aislada para PostgreSQL 16; consulta su [guía de uso](script/pruebas/README.md).
- `imagenes/`: imágenes de los diagramas originales.
- `VP/`: proyecto original de Visual Paradigm y revisiones históricas.

## Datos y configuración históricos

Los scripts y el código incluyen usuarios y contraseñas heredados de ejemplo. Deben usarse únicamente en un entorno local y aislado de pruebas; **no son credenciales aptas para producción**. La configuración de conexión y el manejo de contraseñas se revisarán durante la migración. No se deben añadir credenciales reales ni archivos de configuración privados al repositorio.

Las carpetas generadas `proyectoUII/build/`, `proyectoUII/dist/` y `compilacion-maven/target/` no se versionan. La copia recibida de `build/` contiene bibliotecas antiguas y `dist/` contiene un WAR histórico; un clon no incluye esos artefactos.

Para compilar con JDK 17 y ejecutar las pruebas Java, entra en `compilacion-maven/` y ejecuta `mvn clean verify`. El WAR se genera en `compilacion-maven/target/proyectoUII.war`. La [nota de migración](documentación/MIGRACION-APIS-WEB.md) detalla los cambios, las verificaciones y sus límites. La compilación y el despliegue inicial no demuestran que todos los flujos funcionen.

Para comprobar los scripts de prueba sin usar el servidor PostgreSQL existente, ejecuta `python3 script/pruebas/verificar_aislado.py`. La verificación crea y elimina un clúster temporal privado; no deja una base persistente. Los requisitos, la preparación opcional de una base persistente y las cuentas ficticias están documentados en la guía de pruebas. La aplicación heredada todavía no está configurada para usar esa base.
