package modelo;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;

public class Cliente extends Usuario {
    private static final long serialVersionUID = 1L;
    private String nombreUsuario;
    private String apellidoP;
    private String apellidoM;
    private String telefonoF;
    private String telefonoC;
    private String correoE;


    public String getNombreUsuario() { return this.nombreUsuario; }
    public void setNombreUsuario(String nombreUsuario) { this.nombreUsuario = nombreUsuario; }
    public String getApellidoP() { return this.apellidoP; }
    public void setApellidoP(String apellidoP) { this.apellidoP = apellidoP; }
    public String getApellidoM() { return this.apellidoM; }
    public void setApellidoM(String apellidoM) { this.apellidoM = apellidoM; }
    public String getTelefonoF() { return this.telefonoF; }
    public void setTelefonoF(String telefonoF) { this.telefonoF = telefonoF; }
    public String getTelefonoC() { return this.telefonoC; }
    public void setTelefonoC(String telefonoC) { this.telefonoC = telefonoC; }
    public String getCorreoE() { return this.correoE; }
    public void setCorreoE(String correoE) { this.correoE = correoE; }

    @Override
    public boolean buscarCvePwd() throws Exception {
        if (clave == null || clave.isEmpty() || psswd == null || psswd.isEmpty()) {
            throw new Exception("Cliente.buscar: error de programación, falta indicar clave o contraseña");
        }
        String sql = "select clave, psswd, nombreUsuario, apellidoP, apellidoM, telefonoF, telefonoC, correoE "
                + "from cliente natural join usuario where clave = ? and psswd = ? and tipo = 1";
        try (Connection conexion = AccesoDatos.conectar();
             PreparedStatement sentencia = conexion.prepareStatement(sql)) {
            sentencia.setString(1, clave);
            sentencia.setString(2, psswd);
            try (ResultSet resultado = sentencia.executeQuery()) {
                if (!resultado.next()) return false;
                clave = resultado.getString("clave");
                psswd = resultado.getString("psswd");
                nombreUsuario = resultado.getString("nombreUsuario");
                apellidoP = resultado.getString("apellidoP");
                apellidoM = resultado.getString("apellidoM");
                telefonoF = resultado.getString("telefonoF");
                telefonoC = resultado.getString("telefonoC");
                correoE = resultado.getString("correoE");
                return true;
            }
        }
    }

    @Override
    public int insertar() throws Exception {
        if (clave == null || clave.isEmpty() || psswd == null || psswd.isEmpty()) {
            throw new Exception("Cliente.insertar: error de programación, faltan datos");
        }
        try (Connection conexion = AccesoDatos.conectar()) {
            conexion.setAutoCommit(false);
            try {
                int afectados;
                try (PreparedStatement usuario = conexion.prepareStatement(
                        "insert into usuario (clave, psswd, tipo) values (?, ?, 1)")) {
                    usuario.setString(1, clave);
                    usuario.setString(2, psswd);
                    afectados = usuario.executeUpdate();
                }
                try (PreparedStatement cliente = conexion.prepareStatement(
                        "insert into cliente (clave, nombreUsuario, apellidoP, apellidoM, telefonoF, telefonoC, correoE) "
                        + "values (?, ?, ?, ?, ?, ?, ?)")) {
                    cliente.setString(1, clave);
                    cliente.setString(2, nombreUsuario);
                    cliente.setString(3, apellidoP);
                    cliente.setString(4, apellidoM);
                    cliente.setString(5, telefonoF);
                    cliente.setString(6, telefonoC);
                    cliente.setString(7, correoE);
                    afectados += cliente.executeUpdate();
                }
                conexion.commit();
                return afectados;
            } catch (SQLException | RuntimeException error) {
                try {
                    conexion.rollback();
                } catch (SQLException rollback) {
                    error.addSuppressed(rollback);
                }
                throw error;
            }
        }
    }
}
