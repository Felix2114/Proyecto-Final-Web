package modelo.filtro;

import jakarta.servlet.FilterChain;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import java.lang.reflect.Field;
import modelo.jbs.Identificado;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import static org.mockito.Mockito.*;

class FiltroAccesoTest {
    private FiltroAcceso filtro;
    private Identificado identificado;
    private HttpServletRequest request;
    private HttpServletResponse response;
    private FilterChain chain;

    @BeforeEach
    void preparar() throws Exception {
        filtro = new FiltroAcceso();
        identificado = mock(Identificado.class);
        Field campo = FiltroAcceso.class.getDeclaredField("identificado");
        campo.setAccessible(true);
        campo.set(filtro, identificado);
        request = mock(HttpServletRequest.class);
        response = mock(HttpServletResponse.class);
        chain = mock(FilterChain.class);
    }

    @Test
    void sinSesionRedirigeSinCrearUnaNueva() throws Exception {
        filtro.doFilter(request, response, chain);
        verify(request).getSession(false);
        verify(response).sendRedirect("../index.xhtml");
        verifyNoInteractions(chain, identificado);
    }

    @Test
    void sesionSinUsuarioRedirige() throws Exception {
        when(request.getSession(false)).thenReturn(mock(HttpSession.class));
        when(identificado.isIdentificado()).thenReturn(false);
        filtro.doFilter(request, response, chain);
        verify(response).sendRedirect("../index.xhtml");
        verifyNoInteractions(chain);
    }

    @Test
    void usuarioIdentificadoContinuaEnLaCadena() throws Exception {
        when(request.getSession(false)).thenReturn(mock(HttpSession.class));
        when(identificado.isIdentificado()).thenReturn(true);
        filtro.doFilter(request, response, chain);
        verify(chain).doFilter(request, response);
        verifyNoInteractions(response);
    }
}
