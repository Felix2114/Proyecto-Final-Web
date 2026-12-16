package modelo;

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
        String output = new String(child.getInputStream().readAllBytes(), java.nio.charset.StandardCharsets.UTF_8);
        assertEquals(0, child.waitFor(), output);
        return output.trim();
    }

    @Test
    void usaConfiguracionExternaCompletaSinExponerLaContrasena() throws Exception {
        assertEquals("externa", ejecutar(Map.of(
                "TIENDASW_DB_URL", "jdbc:postgresql://127.0.0.1:12345/pruebas?password=secreto-url",
                "TIENDASW_DB_USER", "usuario_prueba",
                "TIENDASW_DB_PASSWORD", "secreto-prueba")));
    }

    @Test
    void rechazaConfiguracionIncompletaEnVezDeUsarLaHeredada() throws Exception {
        assertEquals("incompleta", ejecutar(Map.of("TIENDASW_DB_URL", "jdbc:postgresql://127.0.0.1/pruebas")));
    }

    @Test
    void conservaConfiguracionHeredadaSiNoHayVariables() throws Exception {
        assertEquals("heredada", ejecutar(Map.of()));
    }

    public static class Probe {
        public static void main(String[] args) throws Exception {
            try {
                AccesoDatos acceso = new AccesoDatos();
                String descripcion = acceso.toString();
                if (descripcion.contains("secreto-prueba") || descripcion.contains("secreto-url")) {
                    throw new AssertionError("La descripción reveló credenciales");
                }
                var campo = AccesoDatos.class.getDeclaredField("sUrl");
                campo.setAccessible(true);
                String valor = (String) campo.get(null);
                String externa = System.getenv("TIENDASW_DB_URL");
                if (externa != null && !externa.equals(valor)) {
                    throw new AssertionError("No se usó la URL externa");
                }
                if (externa == null && !"jdbc:postgresql://localhost/tiendasw".equals(valor)) {
                    throw new AssertionError("Cambió la URL heredada");
                }
                System.out.println(externa == null ? "heredada" : "externa");
            } catch (IllegalStateException esperado) {
                System.out.println("incompleta");
            }
        }
    }
}
