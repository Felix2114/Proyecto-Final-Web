package modelo;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.GregorianCalendar;

/** Se ejecuta solo desde verificar_cdi_aislado.py contra su base temporal. */
public final class JdbcAisladoProbe {
    private static void comprobar(boolean condicion, String mensaje) {
        if (!condicion) throw new AssertionError(mensaje);
    }

    private static Cliente cliente(String clave) {
        Cliente cliente = new Cliente();
        cliente.setClave(clave);
        cliente.setPsswd("Prueba123");
        cliente.setNombreUsuario("Óscar d'Oro");
        cliente.setApellidoP("Muñoz");
        cliente.setApellidoM("Pérez");
        cliente.setTelefonoF("1234567890");
        cliente.setCorreoE("ejemplo@prueba.local");
        return cliente;
    }

    public static void main(String[] args) throws Exception {
        String url = System.getenv("TIENDASW_DB_URL");
        if (!"1".equals(System.getenv("TIENDASW_PRUEBA_DESECHABLE")) || url == null
                || !url.matches("jdbc:postgresql://127\\.0\\.0\\.1:[0-9]+/tiendasw_pruebas")) {
            throw new IllegalStateException("Ejecute esta prueba solo desde el entorno temporal aislado");
        }
        Usuario administrador = new Usuario();
        administrador.setClave("adminprueba");
        administrador.setPsswd("Prueba123");
        comprobar(administrador.buscarCvePwd(), "No se autenticó el administrador");
        administrador.setClave("' OR '1'='1");
        comprobar(!administrador.buscarCvePwd(), "El usuario aceptó una inyección SQL");
        Cliente intento = cliente("' OR '1'='1");
        comprobar(!intento.buscarCvePwd(), "El cliente aceptó una inyección SQL");

        Cliente nuevo = cliente("jdbcprueba");
        comprobar(nuevo.insertar() == 2, "El alta de cliente no guardó ambas filas");
        Cliente consultado = cliente("jdbcprueba");
        comprobar(consultado.buscarCvePwd(), "No se encontró el cliente registrado");
        comprobar("Óscar d'Oro".equals(consultado.getNombreUsuario()), "Se alteraron caracteres del cliente");
        comprobar(consultado.getTelefonoC() == null, "No se conservó el teléfono opcional nulo");
        Cliente incorrecto = cliente("jdbcrollback");
        incorrecto.setTelefonoF("12345678901");
        try {
            incorrecto.insertar();
            throw new AssertionError("La inserción inválida debía fallar");
        } catch (SQLException esperado) {
            try (Connection conexion = AccesoDatos.conectar();
                 PreparedStatement sentencia = conexion.prepareStatement("select count(*) from usuario where clave = ?")) {
                sentencia.setString(1, "jdbcrollback");
                try (ResultSet resultado = sentencia.executeQuery()) {
                    resultado.next();
                    comprobar(resultado.getInt(1) == 0, "No se revirtió el alta parcial");
                }
            }
        }

        Articulo inyeccion = new Articulo();
        inyeccion.setClave("' OR '1'='1");
        comprobar(!inyeccion.buscar() && inyeccion.eliminar() == 0, "La clave alteró la consulta o la baja");
        Articulo articulo = new Articulo();
        articulo.setClave("SW00999");
        articulo.setNombre("Árbol d'Oro \"suite\"");
        articulo.setMarca("Compañía");
        articulo.setFechaSalida(new GregorianCalendar(2020, 11, 31).getTime());
        articulo.setTipo("Software");
        articulo.setPrecio(99.5f);
        articulo.setExistencia(3);
        articulo.setRequisitosHW("Memoria");
        articulo.setRequisitosSW("Sistema");
        articulo.setDescripcion("Edición de prueba");
        comprobar(articulo.insertar() == 1, "Falló el alta del artículo");
        Articulo copia = new Articulo();
        copia.setClave("SW00999");
        comprobar(copia.buscar(), "No se encontró el artículo");
        comprobar(articulo.getNombre().equals(copia.getNombre()), "Se alteraron acentos o comillas");
        comprobar("2020-12-31".equals(copia.getFechaSalida().toString()), "Se alteró la fecha");
        copia.setNombre("Edición d'Óscar");
        comprobar(copia.modificar() == 1, "Falló la modificación");
        comprobar(copia.buscar() && "Edición d'Óscar".equals(copia.getNombre()), "No se conservó la modificación");
        comprobar(copia.eliminar() == 1 && !copia.buscar(), "Falló la baja lógica");
        try (Connection conexion = AccesoDatos.conectar();
             PreparedStatement sentencia = conexion.prepareStatement("select bajalogica from articulo where clave = ?")) {
            sentencia.setString(1, "SW00999");
            try (ResultSet resultado = sentencia.executeQuery()) {
                comprobar(resultado.next() && resultado.getInt(1) == 1, "La baja lógica no conservó el registro");
            }
        }
        for (int i = 0; i < 20; i++) comprobar(new Articulo().buscarTodos().length == 12, "Catálogo incorrecto");
        // La consulta abre una conexión adicional: solo debe existir ella mientras se ejecuta.
        try (Connection conexion = AccesoDatos.conectar();
             PreparedStatement sentencia = conexion.prepareStatement(
                     "select count(*) from pg_stat_activity where usename = current_user and datname = current_database()");
             ResultSet resultado = sentencia.executeQuery()) {
            resultado.next();
            comprobar(resultado.getInt(1) == 1, "Quedaron conexiones JDBC abiertas durante el proceso");
        }
        System.out.println("OK: JDBC, transacción, caracteres especiales, fecha y baja lógica.");
    }
}
