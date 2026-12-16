package modelo;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import modelo.jbs.CatalogoBean;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.mockito.MockedStatic;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

/** Prueba decisiones de paginación y preparación de parámetros sin servidor de base de datos. */
class CatalogoArticulosTest {
    private static final class ConexionSimulada implements AutoCloseable {
        final Connection conexion = mock(Connection.class);
        final PreparedStatement cuenta = mock(PreparedStatement.class);
        final PreparedStatement consulta = mock(PreparedStatement.class);
        final ResultSet resultadoCuenta = mock(ResultSet.class);
        final ResultSet resultadoConsulta = mock(ResultSet.class);
        final MockedStatic<AccesoDatos> acceso;

        ConexionSimulada(long total) throws Exception {
            acceso = mockStatic(AccesoDatos.class);
            acceso.when(AccesoDatos::conectar).thenReturn(conexion);
            when(conexion.prepareStatement(startsWith("select count(*)"))).thenReturn(cuenta);
            when(conexion.prepareStatement(startsWith("select clave"))).thenReturn(consulta);
            when(cuenta.executeQuery()).thenReturn(resultadoCuenta);
            when(resultadoCuenta.next()).thenReturn(true);
            when(resultadoCuenta.getLong(1)).thenReturn(total);
            when(consulta.executeQuery()).thenReturn(resultadoConsulta);
            when(resultadoConsulta.next()).thenReturn(false);
        }

        @Override
        public void close() { acceso.close(); }
    }

    @ParameterizedTest(name = "{0} productos, página solicitada {1}, páginas {2}, página efectiva {3}")
    @CsvSource({
        "0, 1, 1, 1", "0, 9, 1, 1", "1, 1, 1, 1", "9, 1, 1, 1",
        "10, 1, 1, 1", "11, 1, 2, 1", "11, 2, 2, 2", "11, 9, 2, 2",
        "20, 2, 2, 2", "21, 3, 3, 3"
    })
    void calculaPaginasYAcotaLaSolicitada(long total, int solicitada, long paginas, int esperada) throws Exception {
        try (ConexionSimulada base = new ConexionSimulada(total)) {
            var pagina = new CatalogoArticulos().buscar("", "", "", solicitada, 10);
            assertEquals(total, pagina.getTotal());
            assertEquals(paginas, pagina.getTotalPaginas());
            assertEquals(esperada, pagina.getNumero());
            assertTrue(pagina.getArticulos().isEmpty()); // El ResultSet simulado no contiene filas.
            verify(base.consulta).setInt(4, 10);
            verify(base.consulta).setLong(5, (long) (esperada - 1) * 10);
            verify(base.conexion).setReadOnly(true);
            verify(base.conexion).setTransactionIsolation(Connection.TRANSACTION_REPEATABLE_READ);
            verify(base.conexion).commit();
            verify(base.conexion).close();
        }
    }

    @Test
    void soportaConteosGrandesSinDesbordamiento() throws Exception {
        try (ConexionSimulada base = new ConexionSimulada(Long.MAX_VALUE)) {
            var pagina = new CatalogoArticulos().buscar(null, null, null, Integer.MAX_VALUE, 10);
            assertEquals(922337203685477581L, pagina.getTotalPaginas());
            assertEquals(Integer.MAX_VALUE, pagina.getNumero());
            verify(base.consulta).setLong(5, ((long) Integer.MAX_VALUE - 1) * 10);
        }
    }

    @Test
    void rechazaPaginasYTamaniosInvalidosAntesDeConectar() {
        CatalogoArticulos catalogo = new CatalogoArticulos();
        assertThrows(IllegalArgumentException.class, () -> catalogo.buscar("", "", "", 0, 10));
        assertThrows(IllegalArgumentException.class, () -> catalogo.buscar("", "", "", 1, 0));
        assertThrows(IllegalArgumentException.class, () -> catalogo.buscar("", "", "", 1, 101));
    }

    @Test
    void preparaFiltrosLiteralesComoParametrosParaAmbasConsultas() throws Exception {
        try (ConexionSimulada base = new ConexionSimulada(0)) {
            new CatalogoArticulos().buscar("  100%_!  ", "  d'Óscar  ", null, 1, 10);
            for (PreparedStatement sentencia : new PreparedStatement[] {base.cuenta, base.consulta}) {
                verify(sentencia).setString(1, "%100!%!_!!%");
                verify(sentencia).setString(2, "%d'Óscar%");
                verify(sentencia).setString(3, "%%");
            }
            verify(base.conexion, times(2)).prepareStatement(contains("nombre ilike ? escape '!'"));
            verify(base.conexion).prepareStatement(contains("order by nombre, clave limit ? offset ?"));
        }
    }

    @Test
    void laVistaRespetaPrimeraUltimaYLimpiaFiltros() throws Exception {
        try (ConexionSimulada base = new ConexionSimulada(21)) {
            CatalogoBean vista = new CatalogoBean();
            assertEquals(1, vista.getPagina());
            assertTrue(vista.isPrimera());
            assertFalse(vista.isUltima());
            vista.anterior();
            assertEquals(1, vista.getPagina());
            vista.siguiente();
            assertEquals(2, vista.getPagina());
            vista.siguiente();
            assertEquals(3, vista.getPagina());
            assertTrue(vista.isUltima());
            vista.siguiente();
            assertEquals(3, vista.getPagina());
            vista.setNombre("  Office  ");
            vista.setMarca("  d'Óscar ");
            vista.setCategoria(null);
            vista.anterior(); // Cambiar los filtros desde otra página debe volver a la primera.
            assertEquals(1, vista.getPagina());
            assertEquals("Office", vista.getNombre());
            assertEquals("d'Óscar", vista.getMarca());
            assertEquals("", vista.getCategoria());
            verify(base.consulta).setString(1, "%Office%");
            verify(base.consulta).setString(2, "%d'Óscar%");
            vista.limpiar();
            assertEquals("", vista.getNombre());
            assertEquals("", vista.getMarca());
            assertEquals("", vista.getCategoria());
            assertEquals(1, vista.getPagina());
        }
    }

    @Test
    void sinResultadosLaVistaEsPrimeraYUltima() throws Exception {
        try (ConexionSimulada base = new ConexionSimulada(0)) {
            CatalogoBean vista = new CatalogoBean();
            assertEquals(0, vista.getTotal());
            assertEquals(1, vista.getPagina());
            assertEquals(1, vista.getTotalPaginas());
            assertTrue(vista.isPrimera());
            assertTrue(vista.isUltima());
            assertTrue(vista.getLista().isEmpty());
            vista.siguiente();
            assertEquals(1, vista.getPagina());
        }
    }
}
