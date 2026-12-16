-- Comprueba el conjunto inicial y revierte las operaciones de prueba.
BEGIN;
SET LOCAL client_encoding = 'UTF8';
SET LOCAL search_path = public, pg_catalog;

DO $$
BEGIN
    IF current_database() <> 'tiendasw_pruebas' OR current_setting('server_encoding') <> 'UTF8' THEN
        RAISE EXCEPTION 'Se requiere tiendasw_pruebas con codificación UTF8';
    END IF;
    IF (SELECT count(*) FROM articulo) <> 13 OR
       (SELECT count(*) FROM articulo WHERE bajalogica = 0) <> 12 OR
       (SELECT count(*) FROM articulo WHERE bajalogica = 1) <> 1 THEN
        RAISE EXCEPTION 'Conteo inesperado de artículos';
    END IF;
    IF (SELECT count(*) FROM usuario WHERE tipo = 0 AND clave = 'adminprueba' AND psswd = 'Prueba123') <> 1 OR
       (SELECT count(*) FROM cliente NATURAL JOIN usuario WHERE tipo = 1 AND psswd = 'Prueba123') <> 2 THEN
        RAISE EXCEPTION 'Faltan cuentas ficticias de administrador o cliente';
    END IF;
    IF (SELECT tipo FROM articulo WHERE clave = 'SW00001') <> 'Ofimática' THEN
        RAISE EXCEPTION 'No se conservó la codificación de los datos históricos';
    END IF;
    IF (SELECT fechasalida FROM articulo WHERE clave = 'SW00003') <> DATE '1012-03-24' THEN
        RAISE EXCEPTION 'Se modificó la fecha histórica conservada';
    END IF;
    IF (SELECT count(*) FROM pg_constraint
        WHERE conrelid IN ('articulo'::regclass, 'cliente'::regclass, 'venta'::regclass,
                           'direccion'::regclass, 'usuario'::regclass)
          AND contype = 'p') <> 5 OR
       (SELECT count(*) FROM pg_constraint
        WHERE conrelid IN ('cliente'::regclass, 'venta'::regclass, 'direccion'::regclass)
          AND contype = 'f') <> 4 THEN
        RAISE EXCEPTION 'No están presentes las claves primarias o foráneas esperadas';
    END IF;
END
$$;

SET LOCAL ROLE tiendasw_pruebas_app;

DO $$
DECLARE
    tabla text;
    operacion text;
BEGIN
    FOREACH tabla IN ARRAY ARRAY['articulo', 'cliente', 'venta', 'direccion', 'usuario'] LOOP
        FOREACH operacion IN ARRAY ARRAY['SELECT', 'INSERT', 'UPDATE', 'DELETE'] LOOP
            IF NOT has_table_privilege(current_user, tabla, operacion) THEN
                RAISE EXCEPTION 'Falta permiso % en %', operacion, tabla;
            END IF;
        END LOOP;
    END LOOP;

    INSERT INTO articulo (clave, nombre, marca, fechasalida, tipo, precio, existencia,
                          requisitosHW, requisitosSW, descripcion, imagen, bajaLogica)
    VALUES ('SW00999', 'Artículo temporal', 'Prueba', DATE '2020-01-01', 'Educativo',
            100, 2, 'Equipo', 'Sistema', 'Prueba temporal', 'SW00001', 0);
    UPDATE articulo SET nombre = 'Artículo modificado' WHERE clave = 'SW00999';
    UPDATE articulo SET bajalogica = 1 WHERE clave = 'SW00999';
    IF NOT EXISTS (SELECT 1 FROM articulo WHERE clave = 'SW00999' AND bajalogica = 1) OR
       EXISTS (SELECT 1 FROM articulo WHERE clave = 'SW00999' AND bajalogica = 0) THEN
        RAISE EXCEPTION 'Falló la comprobación de baja lógica';
    END IF;

    BEGIN
        INSERT INTO cliente (clave, nombreusuario, apellidop, apellidom, telefonof, correoe)
        VALUES ('sinusuario', 'Cliente', 'Sin', 'Usuario', '5550000000', 'sinusuario@example.invalid');
        RAISE EXCEPTION 'La clave foránea de cliente no rechazó el dato inválido';
    EXCEPTION WHEN foreign_key_violation THEN
        NULL;
    END;
END
$$;

ROLLBACK;
