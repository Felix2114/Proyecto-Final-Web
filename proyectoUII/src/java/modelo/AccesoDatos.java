package modelo;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;

/** Conexiones independientes configuradas por el entorno del proceso GlassFish. */
public final class AccesoDatos {
    private AccesoDatos() { }

    public static Connection conectar() throws SQLException {
        String url = System.getenv("TIENDASW_DB_URL");
        String usuario = System.getenv("TIENDASW_DB_USER");
        String password = System.getenv("TIENDASW_DB_PASSWORD");
        if (url == null || url.isBlank() || usuario == null || usuario.isBlank()
                || password == null || password.isBlank()) {
            throw new IllegalStateException("Configure TIENDASW_DB_URL, TIENDASW_DB_USER y TIENDASW_DB_PASSWORD");
        }
        // GlassFish puede iniciar DriverManager antes de descubrir bibliotecas del WAR.
        // Inicializar la clase registra el controlador sin usar Class.newInstance().
        try {
            Class.forName("org.postgresql.Driver", true, AccesoDatos.class.getClassLoader());
        } catch (ClassNotFoundException error) {
            throw new SQLException("No se encontró el controlador PostgreSQL en la aplicación", error);
        }
        return DriverManager.getConnection(url, usuario, password);
    }
}
