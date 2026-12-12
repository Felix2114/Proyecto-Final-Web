# Proyecto Final Web

Proyecto web heredado de catálogo de software, desarrollado con JavaServer Faces y PostgreSQL. Esta versión constituye el punto de partida para su diagnóstico y posterior migración a Java 17 y Jakarta EE.

## Contenido

- `proyectoUII/`: código Java, vistas, recursos y configuración original de NetBeans y Ant.
- `script/`: scripts históricos de creación y llenado de la base de datos.
- `imagenes/`: imágenes de los diagramas originales.
- `VP/`: proyecto original de Visual Paradigm y revisiones históricas.

## Datos y configuración históricos

Los scripts y el código incluyen usuarios y contraseñas heredados de ejemplo. Deben usarse únicamente en un entorno local y aislado de pruebas; **no son credenciales aptas para producción**. La configuración de conexión y el manejo de contraseñas se revisarán durante la migración. No se deben añadir credenciales reales ni archivos de configuración privados al repositorio.

Las carpetas generadas `proyectoUII/build/` y `proyectoUII/dist/` no se versionan. La copia recibida de `build/` contiene bibliotecas antiguas y `dist/` contiene un WAR histórico; por ello, un clon de esta línea base no incluye esos artefactos ni garantiza por sí solo la compilación o ejecución de la versión original. El procedimiento reproducible se documentará después de verificarlo.

Este proyecto todavía no se ha migrado ni se ha comprobado su ejecución en Java 17 o GlassFish como parte de esta línea base.
