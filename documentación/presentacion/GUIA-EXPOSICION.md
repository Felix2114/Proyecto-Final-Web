# Guía de exposición y demostración

- Presentación: **SOFT W-LEARN — diagnóstico, migración y extensión**
- Estudiante: **Felix Jose Hernandez Marrero**
- Docente: **Oscar Pulido Prieto**
- Asignatura: **DESARROLLO DE SISTEMAS WEB**

La presentación consta de 12 diapositivas. El archivo PowerPoint incluye notas de exposición editables y el PDF conserva una copia para consulta. El tiempo siguiente es orientativo; adáptalo al que indique el docente.

## Guion de las diapositivas

| Diapositiva | Qué explicar | Tiempo sugerido |
| --- | --- | --- |
| 1. Portada | Presentar la aplicación y dividir el trabajo en diagnóstico, migración y extensión. | 20 s |
| 2. Problema | El sistema era útil, pero dependía de tecnología y configuración heredadas. El objetivo fue compilar para Java 17 y conservar los flujos acordados. | 40 s |
| 3. Sistema original | El catálogo es público. El administrador puede iniciar sesión y administrar artículos. Aclarar que la captura mostrada es de la versión migrada. | 45 s |
| 4. Arquitectura | Recorrer vista XHTML → bean → modelo/JDBC → PostgreSQL. GlassFish ejecuta el WAR y aporta Faces y CDI. | 45 s |
| 5. Diagnóstico | Java 1.6, APIs `javax`, bibliotecas antiguas, conexión y SQL heredados, sesión y filtro, datos y fechas. Registro y compra eran incompletos. | 55 s |
| 6. Decisión técnica | Maven compila un WAR con `--release 17`. Se probó en GlassFish 7.1.1 con Java 17 y en GlassFish 8.0.5 con Java 21. Explicar que GlassFish 8 necesita Java 21 para ejecutarse. | 55 s |
| 7. API web | Se migraron las APIs Faces y Servlet de `javax` a `jakarta`, sin sustituir indiscriminadamente Java SE. Se actualizaron vistas y descriptores y se conservaron los identificadores de validación. | 45 s |
| 8. CDI | Explicar los cuatro nombres EL y sus ámbitos. La identidad de sesión es administrada por CDI y logout invalida la sesión. La pasivación real no se ha demostrado. | 50 s |
| 9. Base y seguridad | Explicar configuración externa, consultas parametrizadas, cierre de recursos, filtro registrado y comprobación del rol en la acción. Reconocer que las contraseñas de la aplicación siguen en texto plano. | 55 s |
| 10. Funcionalidad nueva | Filtrar por nombre, marca y categoría, combinar y limpiar filtros, y navegar páginas de hasta 10 artículos. La captura corresponde a una ejecución documentada. | 45 s |
| 11. Pruebas | Distinguir 34 unitarias y 3 integraciones Java de solo lectura de las verificaciones históricas más amplias. Las pruebas no demuestran cobertura total ni son una auditoría de seguridad. | 55 s |
| 12. Demostración y límites | Presentar el recorrido en vivo. Indicar que registro y compra siguen como prototipos y que falta sustituir toda la cobertura de integración retirada. | 35 s |

Tiempo de exposición orientativo: **9 minutos**, más la demostración y las preguntas.

## Preparación de la demostración

Usa solo la **base local aislada de datos ficticios**. La secuencia crea, modifica y da de baja un artículo: el registro **permanece** en la base. No ejecutes los scripts de creación o llenado y no elimines datos existentes. Comprueba previamente que dispones de al menos 11 artículos activos si deseas enseñar la segunda página.

1. Abre una terminal en la raíz del repositorio y arranca la aplicación:

   ```bash
   cd '/ruta/a/Proyecto Editado'
   mvn -f compilacion-maven/pom.xml -P iniciar package
   ```

2. Abre [http://127.0.0.1:18080/proyecto/](http://127.0.0.1:18080/proyecto/). Las instrucciones completas y rutas para otra instalación están en el [README](../../README.md).
3. Para el login utiliza la cuenta ficticia **`adminprueba` / `Prueba123`**. La contraseña del rol PostgreSQL es otra y está en la configuración privada local; no necesitas mostrarla en la presentación.
4. Elige una clave que no exista en la tabla `articulo`, incluso entre registros dados de baja. Las claves admiten hasta 7 caracteres; se usa `DM00001` como ejemplo. Antes del alta, comprueba que la consulta siguiente no devuelve filas:

   ```bash
   ( source ~/.config/proyecto-oscar/servidor.env
     PGPASSWORD="$TIENDASW_DB_PASSWORD" psql \
       -h "$OSCAR_PG_HOST" -p "$OSCAR_PG_PORT" -U "$TIENDASW_DB_USER" \
       -d tiendasw_pruebas -c "SELECT clave, nombre, bajalogica FROM articulo WHERE clave = 'DM00001';" )
   ```

   Si hay una fila, elige otra clave de hasta 7 caracteres y sustitúyela también en las consultas. La consulta es de solo lectura. Si configuraste otra ruta mediante `OSCAR_CONFIG`, usa ese archivo en `source`.

## Recorrido en vivo

1. **Catálogo público.** Sin iniciar sesión, entra en **Consultar catálogo**. Muestra que aparecen artículos activos y que no aparecen los controles del administrador.
2. **Filtros.** Busca por parte del nombre, por ejemplo `Editor`, o por categoría `Ofimática`, y pulsa **Filtrar**. Combina los campos si hay datos que coincidan. Después usa **Limpiar filtros**. El contenido depende de los datos de tu base.
3. **Paginación.** Con al menos 11 artículos activos, muestra **Siguiente**, el indicador y **Anterior**. Cambia un filtro desde una página posterior y muestra que la búsqueda vuelve a la primera.
4. **Acceso.** En **Login**, introduce `adminprueba` / `Prueba123`. Vuelve al catálogo y muestra las opciones administrativas.
5. **Alta.** Pulsa **Agregar**. Con una clave que hayas comprobado libre, por ejemplo `DM00001`, introduce datos ficticios:

   | Campo | Ejemplo |
   | --- | --- |
   | Clave | `DM00001` |
   | Nombre | `Demo Migracion` |
   | Marca | `DemoSoft` |
   | Categoría | `Demo` |
   | Precio | `150` |
   | Existencia | `5` |
   | Fecha | `2024-10-15` |
   | Requisitos de hardware | `Equipo de prueba` |
   | Requisitos de software | `Sistema de prueba` |
   | Descripción | `Artículo ficticio de demostración` |

   Guarda y localiza el artículo en el catálogo. La aplicación utiliza la clave como nombre de imagen cuando no se especifica otra; el formulario no sube un archivo, de modo que el artículo nuevo puede mostrarse sin imagen. No crees una imagen en el proyecto durante la demostración solo para ocultar esa limitación.
6. **Modificación.** Filtra por `Demo Migracion`, elige la opción de modificar y cambia el nombre a `Demo Migracion V2`. Guarda y vuelve a filtrar para comprobarlo. Conserva una existencia mayor que cero.
7. **Baja lógica.** Elige la opción para eliminar el artículo ficticio y confirma. Comprueba que ya no aparece entre los artículos activos.
8. **Comprobación SQL.** Repite la consulta de preparación para la clave elegida. La fila debe seguir presente y `bajalogica` debe ser `1`. Si es `0` o no aparece, explica el resultado observado; no lo presentes como una prueba aprobada.
9. **Cierre y restricción.** Pulsa **Logout**. Intenta abrir directamente [http://127.0.0.1:18080/proyecto/faces/articuloEdicion.xhtml](http://127.0.0.1:18080/proyecto/faces/articuloEdicion.xhtml): para un visitante se espera HTTP 403. Comprueba además que el catálogo siga accesible.

Después puedes detener solo GlassFish con:

```bash
mvn -f compilacion-maven/pom.xml -P detener validate
```

PostgreSQL y el artículo dado de baja permanecen. Para repetir la demostración elige una clave libre diferente; no borres ni restablezcas la base.

## Evidencia y límites

- Los resultados de **34 pruebas unitarias** y **3 pruebas Java de integración de solo lectura** se registraron el 16/12/2026. Los comandos actuales aparecen en [README.md](../../README.md). Las tres integraciones necesitan activar `OSCAR_INTEGRACION_LOCAL=1` y un servidor configurado.
- Las comprobaciones históricas más amplias abarcaron los flujos descritos en el informe, con datos aislados; los scripts Python que las coordinaban fueron retirados. La suite actual no reemplaza toda esa cobertura.
- El proyecto compara una copia reconstruida del original; no demuestra identidad completa con la instalación real de 2012. Tampoco acredita pasivación CDI, NetBeans, todos los navegadores ni todas las zonas horarias.
- La captura de inicio corresponde a `documentación/capturas-regresion/migrado-inicio.png` y la de filtros a `documentación/evidencias-filtros/catalogo-con-filtros.png` del espacio de trabajo externo al repositorio, registradas el 16/12/2026. Ambas están incrustadas en la presentación.
- El informe [Diagnóstico y plan de migración](../INFORME-DIAGNOSTICO-Y-PLAN.pdf), [CHANGELOG](../../CHANGELOG.md) y [README](../../README.md) reúnen el detalle y sus límites. Referencias técnicas: [GlassFish 7](https://glassfish.org/download.html), [GlassFish 8](https://glassfish.org/download_gf8.html), [Jakarta Faces 4](https://jakarta.ee/specifications/faces/4.0/) y [CDI 4](https://jakarta.ee/specifications/cdi/4.0/).
- La rúbrica actual y el tiempo definitivo de exposición deben confirmarse con el docente. La excepción JMX observada al detener GlassFish 8 sigue pendiente de investigación.
