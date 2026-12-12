/* BD: tiendasw
   usr bd: usrtiendasw
   pwd bd: usrtiendasw
CREATE DATABASE tiendasw ENCODING = 'LATIN1';
*/

CREATE TABLE articulo (
	clave varchar(7) NOT NULL,
	nombre varchar(50) NOT NULL,
	marca varchar(50) NOT NULL,
	fechasalida date NOT NULL,
	tipo varchar(10) NOT NULL,
	precio float4 NOT NULL,
	existencia int4 NOT NULL,
	requisitosHW text NOT NULL,
	requisitosSW text NOT NULL,
	descripcion text NOT NULL,
	imagen varchar(20) NOT NULL,
	bajaLogica int2 NOT NULL,
	PRIMARY KEY (clave)
);
CREATE TABLE cliente (
	clave varchar(20) NOT NULL,
	nombreUsuario varchar(20) NOT NULL,
	apellidoP varchar(20) NOT NULL,
	apellidoM varchar(20) NOT NULL,
	telefonoF varchar(10) NOT NULL,
	telefonoC varchar(10),
	correoE varchar(60) NOT NULL,
	PRIMARY KEY (clave)
);
CREATE TABLE venta (
	articuloclave varchar(7) NOT NULL,
	fecha date NOT NULL,
	apartado int2 NOT NULL,
	claveVenta varchar(10) NOT NULL,
	PRIMARY KEY (articuloclave)
);
CREATE TABLE direccion (
	calle varchar(80) NOT NULL,
	numExt varchar(4) NOT NULL,
	numInt varchar(5) NOT NULL,
	colonia varchar(80) NOT NULL,
	ciudad varchar(80) NOT NULL,
	estado varchar(30) NOT NULL,
	codigopostal varchar(5) NOT NULL,
	ventaarticuloclave varchar(7) NOT NULL,
	PRIMARY KEY (ventaarticuloclave)
);
CREATE TABLE usuario (
	clave varchar(20) NOT NULL,
	psswd varchar(12) NOT NULL,
	tipo int2 NOT NULL,
	PRIMARY KEY (clave)
);
ALTER TABLE venta ADD CONSTRAINT FKventa909427 FOREIGN KEY (articuloclave) REFERENCES articulo (clave);
ALTER TABLE venta ADD CONSTRAINT FKventa682258 FOREIGN KEY (claveVenta) REFERENCES cliente (clave);
ALTER TABLE cliente ADD CONSTRAINT FKcliente229643 FOREIGN KEY (clave) REFERENCES usuario (clave);
ALTER TABLE direccion ADD CONSTRAINT FKdireccion370582 FOREIGN KEY (ventaarticuloclave) REFERENCES venta (articuloclave);


/*Usuario y Permisos*/
CREATE USER usrtiendasw WITH PASSWORD 'usrtiendasw';

GRANT select, insert, delete, update ON articulo TO usrtiendasw;
GRANT select, insert, delete, update ON cliente TO usrtiendasw;
GRANT select, insert, delete, update ON venta TO usrtiendasw;
GRANT select, insert, delete, update ON direccion TO usrtiendasw;
GRANT select, insert, delete, update ON usuario TO usrtiendasw;