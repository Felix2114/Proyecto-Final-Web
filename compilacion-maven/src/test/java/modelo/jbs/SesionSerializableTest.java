package modelo.jbs;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.ObjectInputStream;
import java.io.ObjectOutputStream;
import java.lang.reflect.Field;
import modelo.AccesoDatos;
import modelo.Articulo;
import modelo.Cliente;
import modelo.Usuario;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.mock;

class SesionSerializableTest {
    private <T> T copiar(T objeto, Class<T> tipo) throws Exception {
        var bytes = new ByteArrayOutputStream();
        try (var salida = new ObjectOutputStream(bytes)) {
            salida.writeObject(objeto);
        }
        try (var entrada = new ObjectInputStream(new ByteArrayInputStream(bytes.toByteArray()))) {
            return tipo.cast(entrada.readObject());
        }
    }

    private Field accesoDatos(Class<?> clase, Object objeto) throws Exception {
        Field campo = clase.getDeclaredField("oAD");
        campo.setAccessible(true);
        campo.set(objeto, mock(AccesoDatos.class));
        return campo;
    }

    @Test
    void conservaUsuarioYRolAlSerializar() throws Exception {
        var usuario = new Cliente();
        usuario.setClave("cliente01");
        var sesion = new Identificado();
        sesion.setUsuario(usuario);
        var copia = copiar(sesion, Identificado.class);
        assertTrue(copia.isIdentificado());
        assertTrue(copia.isCliente());
        assertFalse(copia.isAdministrador());
        assertEquals("cliente01", copia.getUsuario().getClave());

        sesion.setUsuario(new Usuario());
        assertTrue(copiar(sesion, Identificado.class).isAdministrador());
    }

    @Test
    void conservaArticuloDuranteLaEdicionAlSerializar() throws Exception {
        var articulo = new Articulo();
        articulo.setClave("SW00001");
        articulo.setNombre("Producto de prueba");
        var edicion = new EdicionArticulo();
        edicion.setArticulo(articulo);
        edicion.setOpe("modificar");
        var copia = copiar(edicion, EdicionArticulo.class);
        assertEquals("modificar", copia.getOpe());
        assertEquals("SW00001", copia.getArticulo().getClave());
        assertEquals("Producto de prueba", copia.getArticulo().getNombre());
    }

    @Test
    void noSerializaLosObjetosDeAccesoADatos() throws Exception {
        var cliente = new Cliente();
        Field accesoUsuario = accesoDatos(Usuario.class, cliente);
        Field accesoCliente = accesoDatos(Cliente.class, cliente);
        var copiaCliente = copiar(cliente, Cliente.class);
        assertNull(accesoUsuario.get(copiaCliente));
        assertNull(accesoCliente.get(copiaCliente));

        var articulo = new Articulo();
        Field accesoArticulo = accesoDatos(Articulo.class, articulo);
        assertNull(accesoArticulo.get(copiar(articulo, Articulo.class)));
    }
}
