-- Datos originales convertidos de ISO-8859-1 a UTF-8 y datos ficticios.
BEGIN;
SET LOCAL client_encoding = 'UTF8';
SET LOCAL search_path = public, pg_catalog;
DO $$
BEGIN
    IF current_database() <> 'tiendasw_pruebas' THEN
        RAISE EXCEPTION 'Este script solo se ejecuta en la base tiendasw_pruebas';
    END IF;
    IF current_setting('server_encoding') <> 'UTF8' THEN
        RAISE EXCEPTION 'La base de pruebas debe usar codificación UTF8';
    END IF;
END
$$;

--++++++++++  ALTA DE ARTICULOS   +++++++++++++++++

INSERT INTO articulo(clave, nombre, marca, fechasalida, tipo, precio, existencia, requisitosHW, requisitosSW, descripcion, imagen, bajaLogica)
VALUES (
	'SW00001',
	'Office 2010',
	'Microsoft',
	'2015-03-15',
	'Ofimática',
	3000,
	4,
	'Procesador: 500 MHz
RAM: 256 MB
Disco duro: 3 GB
Monitor: 1024 x 576',
	'Sistema operativo: Windows XP SP3 (32 bits) en adelante
Adicionales: Internet Explorer 6',
	'Microsoft Office 2010 (nombre código Office 14) es una versión de la suite ofimática Microsoft Office de Microsoft y sucesora de Microsoft Office 2007. Office 2010 incluye compatibilidad extendida para diversos formatos de archivos, actualizaciones de la interfaz de usuario, y una experiencia de usuario refinada. Es compatible con Windows XP SP3 (32-bit), Windows Vista SP1 y Windows 7. Por primera vez y con la introducción de Office 2010, la suite está disponible en una compilación para arquitecturas de 64 bits, aunque sólo para los sistemas operativos de núcleo NT 6.x, como Windows Vista, Windows 7 y Windows Server 2008/2008 R2. Los sistemas operativos de 64 bits anteriores de núcleo NT 5.x como Windows XP Professional x64 Edition y Windows Server 2003/2003 R2 no están soportados oficialmente.
    ',
    'SW00001',
	0
);

INSERT INTO articulo(clave, nombre, marca, fechasalida, tipo, precio, existencia, requisitosHW, requisitosSW, descripcion, imagen, bajaLogica)
VALUES (
	'SW00002',
	'Windows 7 Ultimate 32 & 64 bits',
	'Microsoft',
	'2008-03-15 ',
	'Operativo',
	5000,
	13,
	'Procesador: 1 GHz
RAM: 1 GB para 32 bits y 2 GB para 64 bits
Tarjeta gráfica: Dx9 con soporte de controladores WDDM 1.0
Disco duro: 16 GB para 32 bits y 20 GB para 64 bits
Lector: DVD-R',
	'N/D',
	'Añade sobre la edición Professional de Windows 7, características de seguridad y protección de datos como BitLocker en discos duros externos e internos, Applocker, Direct Access, BranchCache, soporte a imágenes virtualizadas de discos duros (en formato VHD) y el paquete de opción multilenguaje. únicamente se vende por volumen bajo contrato empresarial Microsoft software Assurance. También es la única que da derecho a la suscripción del paquete de optimización de escritorio MDOP.',
    'SW00002',
	0
);

INSERT INTO articulo(clave, nombre, marca, fechasalida, tipo, precio, existencia, requisitosHW, requisitosSW, descripcion, imagen, bajaLogica)
VALUES (
	'SW00003',
	'AutoCAD',
	'AutoDesk',
	'1012-03-24',
	'Desarrollo',
	7251,
	0,
	'Procesador: Intel Pentium 4
Procesador: AMD Athlon Dual Core 3.0 GHz
RAM: 4 GB
Monitor: 1024 x 768 con color verdadero
Disco duro: 2 GB',
	'Sistema operativo: Windows XP (SP3) en adelante
Navegador: Internet Explorer 7.0
.NET Framework 4.0',
	'Autodesk AutoCAD es un programa de diseño asistido por computadora para dibujo en dos y tres dimensiones. Actualmente es desarrollado y comercializado por la empresa Autodesk. El término AutoCAD surge como creación de la compañía Autodesk, teniendo su primera aparición en 1982. AutoCAD es un software reconocido a nivel internacional por sus amplias capacidades de edición, que hacen posible el dibujo digital de planos de edificios o la recreación de imágenes en 3D. ',
    'SW00003',
	0
);

INSERT INTO articulo(clave, nombre, marca, fechasalida, tipo, precio, existencia, requisitosHW, requisitosSW, descripcion, imagen, bajaLogica)
VALUES (
	'SW00004',
	'Rosetta Stone',
	'Rosetta Stone Ltd',
	'2010-07-21',
	'Educativo',
	1500,
	10,
	'Procesador: 500 Mhz
RAM: 128 MB
Disco duro: 125 MB
Resolución de pantalla: 800 x 600',
	'Sistema operativo: Windows 2000 en adelante
Sistema operativo: Mac OS 10.3.9 en adelante',
	'Rosetta Stone es un programa para aprender idiomas que es producido por Rosetta Stone, Inc.. El título de este programa es una referencia a la Piedra Rosetta, una piedra con inscripciones que ayudó a los investigadores a descifrar la escritura del Egipcio Antiguo. ',
    'SW00004',
	0
);

-- Nueve productos ficticios: ocho activos y uno con baja lógica.
-- Reutilizan una imagen incluida para no depender de recursos nuevos.
INSERT INTO articulo (clave, nombre, marca, fechasalida, tipo, precio, existencia, requisitosHW, requisitosSW, descripcion, imagen, bajaLogica) VALUES
('SW00005', 'Editor de Texto Prueba', 'DemoSoft', '2018-02-01', 'Ofimática', 100, 8, 'Equipo de prueba', 'Sistema de prueba', 'Artículo ficticio para pruebas.', 'SW00001', 0),
('SW00006', 'Hoja de Cálculo Prueba', 'DemoSoft', '2019-03-01', 'Ofimática', 125, 6, 'Equipo de prueba', 'Sistema de prueba', 'Artículo ficticio para pruebas.', 'SW00001', 0),
('SW00007', 'Aprende Matemáticas', 'EduDemo', '2020-04-01', 'Educativo', 200, 5, 'Equipo de prueba', 'Sistema de prueba', 'Artículo ficticio para pruebas.', 'SW00001', 0),
('SW00008', 'Aprende Idiomas', 'EduDemo', '2021-05-01', 'Educativo', 220, 0, 'Equipo de prueba', 'Sistema de prueba', 'Artículo ficticio sin existencias.', 'SW00001', 0),
('SW00009', 'Herramienta de Desarrollo', 'DevDemo', '2022-06-01', 'Desarrollo', 300, 3, 'Equipo de prueba', 'Sistema de prueba', 'Artículo ficticio para pruebas.', 'SW00001', 0),
('SW00010', 'Diseño y Gráficos', 'DevDemo', '2023-07-01', 'Desarrollo', 350, 4, 'Equipo de prueba', 'Sistema de prueba', 'Artículo ficticio para pruebas.', 'SW00001', 0),
('SW00011', 'Sistema Operativo Demo', 'Sistema', '2024-08-01', 'Operativo', 400, 7, 'Equipo de prueba', 'Sistema de prueba', 'Artículo ficticio para pruebas.', 'SW00001', 0),
('SW00012', 'Producto de Estreno', 'DemoSoft', '2099-09-01', 'Operativo', 500, 2, 'Equipo de prueba', 'Sistema de prueba', 'Artículo ficticio con fecha futura.', 'SW00001', 0),
('SW00013', 'Producto Dado de Baja', 'DemoSoft', '2020-01-01', 'Ofimática', 99, 1, 'Equipo de prueba', 'Sistema de prueba', 'Artículo ficticio para comprobar baja lógica.', 'SW00001', 1);

-- Cuentas ficticias, contraseñas exclusivamente de prueba local.
INSERT INTO usuario (clave, psswd, tipo) VALUES
('adminprueba', 'Prueba123', 0),
('cliente01', 'Prueba123', 1),
('cliente02', 'Prueba123', 1);

INSERT INTO cliente (clave, nombreusuario, apellidop, apellidom, telefonof, telefonoc, correoe) VALUES
('cliente01', 'Cliente', 'Uno', 'Prueba', '5550000001', NULL, 'cliente01@example.invalid'),
('cliente02', 'Cliente', 'Dos', 'Prueba', '5550000002', '5550000003', 'cliente02@example.invalid');

COMMIT;
