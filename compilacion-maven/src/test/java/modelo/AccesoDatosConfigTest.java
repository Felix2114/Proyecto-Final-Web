package modelo;

import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.util.Map;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class AccesoDatosConfigTest {
    private String ejecutar(Map<String, String> variables) throws Exception {
        String javaBin = Path.of(System.getProperty("java.home"), "bin", "java").toString();
        String classpath = System.getProperty("surefire.test.class.path", System.getProperty("java.class.path"));
        var proceso = new ProcessBuilder(javaBin, "-cp", classpath, Probe.class.getName());
        proceso.redirectErrorStream(true);
        proceso.environment().keySet().removeIf(key -> key.startsWith("TIENDASW_DB_"));
        proceso.environment().putAll(variables);
        Process child = proceso.start();
        String output = new String(child.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
        assertEquals(0, child.waitFor(), output);
        return output.trim();
    }

    @Test
    void rechazaLaAusenciaDeConfiguracion() throws Exception {
        assertEquals("incompleta", ejecutar(Map.of()));
    }

    @Test
    void rechazaConfiguracionParcialOVacia() throws Exception {
        assertEquals("incompleta", ejecutar(Map.of("TIENDASW_DB_URL", "jdbc:postgresql://127.0.0.1/pruebas")));
        assertEquals("incompleta", ejecutar(Map.of("TIENDASW_DB_URL", "jdbc:postgresql://127.0.0.1/pruebas",
                "TIENDASW_DB_USER", "prueba", "TIENDASW_DB_PASSWORD", " ")));
    }

    @Test
    void informaElFalloDeConexionConConfiguracionCompleta() throws Exception {
        assertEquals("conexion-fallida", ejecutar(Map.of(
                "TIENDASW_DB_URL", "jdbc:postgresql://127.0.0.1:1/pruebas?connectTimeout=2",
                "TIENDASW_DB_USER", "prueba", "TIENDASW_DB_PASSWORD", "solo-prueba")));
    }

    public static class Probe {
        public static void main(String[] args) throws Exception {
            try (var conexion = AccesoDatos.conectar()) {
                throw new AssertionError("No se esperaba una conexión al puerto de prueba");
            } catch (IllegalStateException esperado) {
                System.out.println("incompleta");
            } catch (java.sql.SQLException esperado) {
                System.out.println("conexion-fallida");
            }
        }
    }
}
