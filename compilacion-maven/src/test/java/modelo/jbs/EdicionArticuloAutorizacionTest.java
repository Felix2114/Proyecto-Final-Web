package modelo.jbs;

import jakarta.faces.context.ExternalContext;
import jakarta.faces.context.FacesContext;
import java.lang.reflect.Field;
import modelo.Articulo;
import modelo.Cliente;
import modelo.Usuario;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

class EdicionArticuloAutorizacionTest {
    private EdicionArticulo edicion(Identificado identificado, String operacion, Articulo articulo) throws Exception {
        EdicionArticulo bean = new EdicionArticulo();
        Field campo = EdicionArticulo.class.getDeclaredField("identificado");
        campo.setAccessible(true);
        campo.set(bean, identificado);
        bean.setOpe(operacion);
        bean.setArticulo(articulo);
        return bean;
    }

    @Test
    void visitanteYClienteNoEjecutanNingunaOperacion() throws Exception {
        Identificado visitante = new Identificado();
        Identificado cliente = new Identificado();
        cliente.setUsuario(new Cliente());
        FacesContext contexto = mock(FacesContext.class);
        ExternalContext externo = mock(ExternalContext.class);
        when(contexto.getExternalContext()).thenReturn(externo);
        try (var contextoEstatico = mockStatic(FacesContext.class)) {
            contextoEstatico.when(FacesContext::getCurrentInstance).thenReturn(contexto);
            for (Identificado identidad : new Identificado[] {null, visitante, cliente}) {
                for (String operacion : new String[] {"insertar", "modificar", "eliminar"}) {
                    Articulo articulo = mock(Articulo.class);
                    assertNull(edicion(identidad, operacion, articulo).almacena());
                    verifyNoInteractions(articulo);
                }
            }
        }
        verify(externo, times(9)).responseSendError(403, "Acceso restringido");
        verify(contexto, times(9)).responseComplete();
    }

    @Test
    void administradorEjecutaSoloLaOperacionSolicitada() throws Exception {
        Identificado admin = new Identificado();
        admin.setUsuario(new Usuario());
        for (String operacion : new String[] {"insertar", "modificar", "eliminar"}) {
            Articulo articulo = mock(Articulo.class);
            when(articulo.insertar()).thenReturn(1);
            when(articulo.modificar()).thenReturn(1);
            when(articulo.eliminar()).thenReturn(1);
            assertEquals("consultarCatalogo", edicion(admin, operacion, articulo).almacena());
            switch (operacion) {
                case "insertar" -> verify(articulo).insertar();
                case "modificar" -> verify(articulo).modificar();
                case "eliminar" -> verify(articulo).eliminar();
                default -> fail("Operación inesperada");
            }
            verifyNoMoreInteractions(articulo);
        }
    }

    @Test
    void altaNoBuscaUnArticuloSinClave() throws Exception {
        Identificado admin = new Identificado();
        admin.setUsuario(new Usuario());
        Articulo articulo = mock(Articulo.class);
        EdicionArticulo bean = edicion(admin, "insertar", articulo);
        assertSame(articulo, bean.getArticulo());
        verify(articulo, never()).buscar();
    }

    @Test
    void operacionDesconocidaNoModificaDatos() throws Exception {
        Identificado admin = new Identificado();
        admin.setUsuario(new Usuario());
        Articulo articulo = mock(Articulo.class);
        assertEquals("failure", edicion(admin, "desconocida", articulo).almacena());
        verifyNoInteractions(articulo);
    }

    @Test
    void administradorRecibeFalloSiNoSeModificoNingunaFila() throws Exception {
        Identificado admin = new Identificado();
        admin.setUsuario(new Usuario());
        Articulo articulo = mock(Articulo.class);
        when(articulo.modificar()).thenReturn(0);
        assertEquals("failure", edicion(admin, "modificar", articulo).almacena());
        verify(articulo).modificar();
        verifyNoMoreInteractions(articulo);
    }
}
