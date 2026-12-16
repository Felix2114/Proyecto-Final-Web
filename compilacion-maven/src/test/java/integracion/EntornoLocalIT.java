package integracion;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.Statement;
import java.time.Duration;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.condition.EnabledIfEnvironmentVariable;

/** Comprobaciones optativas y de solo lectura sobre el entorno ya iniciado. */
@EnabledIfEnvironmentVariable(named = "OSCAR_INTEGRACION_LOCAL", matches = "1")
class EntornoLocalIT {
    private static final String BASE = System.getenv().getOrDefault(
            "OSCAR_HTTP_URL", "http://127.0.0.1:18080/proyecto/");
    private final HttpClient http = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5)).followRedirects(HttpClient.Redirect.NORMAL).build();

    private HttpResponse<String> get(String path) throws Exception {
        HttpRequest request = HttpRequest.newBuilder(URI.create(BASE + path))
                .timeout(Duration.ofSeconds(15)).GET().build();
        return http.send(request, HttpResponse.BodyHandlers.ofString());
    }

    @Test
    void inicioYCatalogoPublicoResponden() throws Exception {
        HttpResponse<String> inicio = get("");
        HttpResponse<String> catalogo = get("faces/consultarCatalogo.xhtml");
        assertEquals(200, inicio.statusCode());
        assertEquals(200, catalogo.statusCode());
        assertTrue(catalogo.body().contains("<form"), "El catálogo debe renderizar su formulario");
    }

    @Test
    void visitanteNoAccedeALaEdicion() throws Exception {
        assertEquals(403, get("faces/articuloEdicion.xhtml").statusCode());
    }

    @Test
    void postgresqlPermiteLeerArticulos() throws Exception {
        String url = System.getenv("TIENDASW_DB_URL");
        String usuario = System.getenv("TIENDASW_DB_USER");
        String password = System.getenv("TIENDASW_DB_PASSWORD");
        assertTrue(url != null && usuario != null && password != null,
                "Configura las variables JDBC antes de ejecutar la integración");
        try (Connection conexion = DriverManager.getConnection(url, usuario, password);
             Statement consulta = conexion.createStatement();
             ResultSet resultado = consulta.executeQuery("SELECT COUNT(*) FROM articulo")) {
            assertTrue(resultado.next());
            assertTrue(resultado.getLong(1) >= 0);
        }
    }
}
