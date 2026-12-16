# Inventario y propuestas de diagramas

Fecha de revisión: 16 de diciembre de 2026. Las imágenes nuevas son **propuestas basadas en el código y los scripts actuales**; necesitan la revisión del estudiante y, cuando corresponda, del docente. No sustituyen automáticamente el proyecto de Visual Paradigm ni se han incorporado a él.

## Material histórico conservado

- `../VP/proyecto JSF UII.vpp`: proyecto histórico de Visual Paradigm. Se inspeccionó su estructura ZIP en modo lectura y contiene entradas de diagramas de clases, entidad-relación, login y alta. No se abrió ni editó con Visual Paradigm en esta revisión, por lo que no se verificó compatibilidad con una versión actual de esa aplicación.
- `../VP/proyecto JSF UII.vpp~3` y `../VP/proyecto JSF UII.vpp~4`: revisiones históricas diferentes; se conservan junto al archivo principal. No se presume que sean intercambiables.
- `../imagenes/`: siete imágenes originales. Se conservaron sin cambios.
- `../script/creacion.sql` y `../script/llenado.sql`: scripts históricos. Se conservan como referencia; la ejecución reproducible utiliza los scripts corregidos de `../script/pruebas/`.

## Comparación de las imágenes originales

| Imagen histórica | Estado respecto de la aplicación actual | Cambios que requiere una versión actual |
| --- | --- | --- |
| `modelo.jpg` | Parcialmente vigente: siguen existiendo `Articulo`, `Usuario`, `Cliente`, `Venta` y `Direccion`, y `Cliente` hereda de `Usuario`. | El acceso JDBC ya no se conserva como campo `oAD`; existe el servicio de búsqueda paginada. El código de `Venta` contiene una lista de artículos y un cliente, pero no declara una asociación con `Direccion`. Compra sigue siendo prototipo. |
| `modelo.jbs.jpg` | Parcialmente vigente: siguen las cuatro clases y algunos métodos. | Reflejar CDI, ámbitos e inyección de `Identificado`; añadir `CatalogoBean`, `CatalogoArticulos` y `Pagina` para el catálogo principal. `ConsultaArticulos` permanece para la variante histórica. |
| `modelo.filtro.jpg` | Desactualizado. | Mostrar el filtro actual, la inyección de `Identificado` y la comprobación de administrador. Los campos y métodos de configuración mostrados en la imagen no están declarados en la clase actual. |
| `modelo.validadores.jpg` | Parcialmente vigente: los tres validadores y sus identificadores permanecen. | Sus tipos proceden de Jakarta Faces. Los validadores de nombre y contraseña se usan en `login.xhtml`; el de fecha se usa en modificación, no en el formulario de alta. |
| `login.jpg` | Desactualizado. | Sustituir la creación manual y `setAttribute` de la sesión por la instancia CDI inyectada, reflejar las consultas parametrizadas y los mensajes actuales. La secuencia propuesta se refiere a `login.xhtml`; el formulario alternativo de la plantilla no está incluido actualmente. |
| `alta.jpg` | Desactualizado. | Representar la verificación de administrador al guardar, JDBC parametrizado y el convertidor de fecha del alta. No atribuir al alta `ValidarFechaSalida`, que está vinculado a modificación. |
| `Diagrama Entidad - Relación1.jpg` | Desactualizado frente al SQL reproducible. | Corregir tipos, longitudes y nulabilidad: por ejemplo, requisitos y descripción de `articulo` son `text`; `cliente.telefonoc` admite nulos, `cliente.correoe` tiene longitud 60 y no admite nulos, y `articulo.clave` no admite nulos. Reflejar las claves y cardinalidades físicas reales. |

Las imágenes históricas son evidencia del proyecto recibido; no representan necesariamente el comportamiento actual. Los diagramas actualizados resumen las relaciones y operaciones relevantes, no muestran todos los getters ni todas las clases de bibliotecas externas.

## Propuestas actuales para revisar

| Contenido | Vista PNG | SVG escalable | Fuente editable Mermaid |
| --- | --- | --- | --- |
| Clases de aplicación, CDI, filtro y validadores | [PNG](actualizados/01-clases-aplicacion.png) | [SVG](actualizados/01-clases-aplicacion.svg) | [MMD](actualizados/01-clases-aplicacion.mmd) |
| Clases de modelo y acceso a datos | [PNG](actualizados/02-clases-modelo.png) | [SVG](actualizados/02-clases-modelo.svg) | [MMD](actualizados/02-clases-modelo.mmd) |
| Secuencia de login | [PNG](actualizados/03-secuencia-login.png) | [SVG](actualizados/03-secuencia-login.svg) | [MMD](actualizados/03-secuencia-login.mmd) |
| Secuencia de alta de producto | [PNG](actualizados/04-secuencia-alta.png) | [SVG](actualizados/04-secuencia-alta.svg) | [MMD](actualizados/04-secuencia-alta.mmd) |
| Estructura física PostgreSQL | [PNG](actualizados/05-esquema-fisico.png) | [SVG](actualizados/05-esquema-fisico.svg) | [MMD](actualizados/05-esquema-fisico.mmd) |

PNG puede abrirse con cualquier visor; SVG es escalable en un navegador. Los archivos `.mmd` son texto editable y pueden representarse con una herramienta Mermaid. Son diagramas independientes: **no son archivos nativos `.vpp`**, y no se ha comprobado su importación o edición en Visual Paradigm. Si el docente exige un proyecto `.vpp` actualizado, habría que reconstruirlos o importarlos y comprobarlos dentro de esa herramienta.

### Notas para interpretar las propuestas

- `CatalogoArticulos.Pagina` es una clase interna estática; aparece como `Pagina` para facilitar la lectura. Las dependencias punteadas reflejan uso, no necesariamente campos permanentes.
- El alta comienza desde el catálogo; la navegación interna de Faces no equivale a una solicitud directa a la URL. El filtro protege las rutas directas y `EdicionArticulo.almacena()` comprueba el rol de nuevo antes de escribir.
- El diagrama de alta representa los resultados de navegación `failure` y `error`; no afirma que existan pantallas de error completas para todas las ramas.
- El diagrama físico refleja el esquema creado por `01_esquema.sql`, no un rediseño propuesto de la base. Los nombres sin comillas aparecen en minúsculas porque PostgreSQL los normaliza así.
- `venta.articuloclave` es a la vez PK y FK, de modo que el esquema admite como máximo una fila de venta por artículo. `direccion.ventaarticuloclave` es PK y FK, así que admite como máximo una dirección por fila de venta. `venta.claveventa` es `varchar(10)` y referencia `cliente.clave`, de `varchar(20)`: la columna de venta no puede almacenar claves de cliente de más de 10 caracteres. Se documentan estas restricciones heredadas sin cambiarlas.
- `venta` y `direccion` existen físicamente, pero no se presenta la compra como una funcionalidad terminada. `bajalogica` y `tipo` no tienen restricciones `CHECK` en el esquema; los diagramas no añaden reglas inexistentes.

## Comprobación del esquema y scripts

Se ejecutaron `01_esquema.sql`, `02_datos.sql`, `03_permisos.sql` y `04_verificacion.sql` en PostgreSQL 16.15, UTF-8 y un clúster desechable. La comprobación comparó el diagrama Mermaid con el catálogo real: **5 tablas, 34 columnas con tipos y nulabilidad, 5 claves primarias, 4 claves foráneas y 5 índices de clave primaria**. Los destinos de las foráneas se comparan con la lista explícita del verificador; se revisaron también las relaciones dibujadas. No se detectaron índices secundarios adicionales ni restricciones `CHECK`, `UNIQUE` o compuestas. No se usó la base persistente ni se inspeccionó una base de producción.

Para repetir la comprobación desde la raíz de `Proyecto Editado`, con Python 3 y herramientas de PostgreSQL 16 instaladas, como usuario normal:

```bash
python3 diagramas/verificar_esquema_aislado.py
```

El script crea su propio clúster y socket en un directorio temporal, rechaza conexiones TCP y elimina el clúster al terminar. La autenticación local `trust` se limita a ese clúster. Una diferencia entre columnas, nulabilidad, PK, FK o índices hace fallar el comando; después de cambiar el esquema también se deben revisar visualmente las cardinalidades y regenerar las imágenes.

## Uso desde IDE y regeneración

- **NetBeans:** abrir como proyecto Maven la carpeta `compilacion-maven/`; debe permanecer junto a `proyectoUII/`, pues el `pom.xml` referencia sus fuentes y vistas. La configuración antigua Ant/NetBeans se conserva como referencia. El ejecutable de NetBeans está instalado, pero no se verificó mediante la interfaz que esta versión abra, compile o despliegue el proyecto.
- **Visual Studio Code:** abrir la carpeta raíz `Proyecto Editado/` para que se vean Maven y las fuentes hermanas. Están instaladas las extensiones Java y Maven en esta máquina; desde la terminal integrada pueden ejecutarse los comandos del [README principal](../README.md). VS Code es el editor; GlassFish y PostgreSQL siguen ejecutándose como procesos externos. No se verificó el despliegue mediante botones o extensiones gráficas del IDE.
- En ambos casos, compilar el WAR con JDK 17; para GlassFish 8 se ejecuta el servidor con Java 21. El despliegue y las pruebas disponibles se documentan en el README principal.

Los PNG y SVG se generaron a partir de los `.mmd` con Mermaid CLI 11.4.2 y Chrome local. Para regenerarlos en Linux con Node.js 20, npm y Chrome instalados, desde `Proyecto Editado/`:

```bash
cat > /tmp/oscar-mermaid-puppeteer.json <<'JSON'
{"executablePath":"/usr/bin/google-chrome","args":["--no-sandbox","--disable-dev-shm-usage"]}
JSON
for fuente in diagramas/actualizados/*.mmd; do
  base="${fuente%.mmd}"
  PUPPETEER_SKIP_DOWNLOAD=1 npx --yes --package=@mermaid-js/mermaid-cli@11.4.2 mmdc \
    -p /tmp/oscar-mermaid-puppeteer.json -b white -i "$fuente" -o "$base.svg"
  PUPPETEER_SKIP_DOWNLOAD=1 npx --yes --package=@mermaid-js/mermaid-cli@11.4.2 mmdc \
    -p /tmp/oscar-mermaid-puppeteer.json -b white -s 2 -i "$fuente" -o "$base.png"
done
```

Ajusta la ruta de Chrome si es distinta. `npx` puede necesitar acceso a npm la primera vez. Las fechas y porcentajes del documento de 2012 son históricos; para la entrega vigente debe seguirse la fecha y rúbrica actuales del docente.
