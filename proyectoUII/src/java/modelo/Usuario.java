package modelo;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;

public class Usuario implements java.io.Serializable {
    private static final long serialVersionUID = 1L;
    protected String clave;
    protected String psswd;


    public void setClave(String clave) { this.clave = clave; }
    public String getClave() { return this.clave; }
    public void setPsswd(String psswd) { this.psswd = psswd; }
    public String getPsswd() { return this.psswd; }

    public boolean buscarCvePwd() throws Exception {
        if (clave == null || clave.isEmpty() || psswd == null || psswd.isEmpty()) {
            throw new Exception("Usuario.buscar: error de programación, falta indicar clave o contraseña");
        }
        String sql = "select clave, psswd from usuario where clave = ? and psswd = ? and tipo = 0";
        try (Connection conexion = AccesoDatos.conectar();
             PreparedStatement sentencia = conexion.prepareStatement(sql)) {
            sentencia.setString(1, clave);
            sentencia.setString(2, psswd);
            try (ResultSet resultado = sentencia.executeQuery()) {
                if (!resultado.next()) return false;
                clave = resultado.getString("clave");
                psswd = resultado.getString("psswd");
                return true;
            }
        }
    }

    public int insertar() throws Exception {
        if (clave == null || clave.isEmpty() || psswd == null || psswd.isEmpty()) {
            throw new Exception("Usuario.insertar: error de programación, faltan datos");
        }
        try (Connection conexion = AccesoDatos.conectar();
             PreparedStatement sentencia = conexion.prepareStatement(
                     "insert into usuario (clave, psswd, tipo) values (?, ?, 0)")) {
            sentencia.setString(1, clave);
            sentencia.setString(2, psswd);
            return sentencia.executeUpdate();
        }
    }
}
