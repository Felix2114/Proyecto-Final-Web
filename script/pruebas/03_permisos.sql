-- El rol debe crearse previamente en la instancia aislada, sin privilegios elevados.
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
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'tiendasw_pruebas_app') THEN
        RAISE EXCEPTION 'Debe crearse antes el rol tiendasw_pruebas_app';
    END IF;
END
$$;

GRANT CONNECT ON DATABASE tiendasw_pruebas TO tiendasw_pruebas_app;
GRANT USAGE ON SCHEMA public TO tiendasw_pruebas_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE articulo, cliente, venta, direccion, usuario
    TO tiendasw_pruebas_app;

COMMIT;
