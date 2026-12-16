package modelo;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.Date;
import java.util.List;

public class Articulo implements java.io.Serializable {
    private static final long serialVersionUID = 1L;
    private String clave;
    private String nombre;
    private String marca;
    private Date fechaSalida;
    private String tipo;
    private float precio;
    private int existencia;
    private String requisitosHW;
    private String requisitosSW;
    private String descripcion;
    private String imagen;
    private int bajaLogica = 0;


    public String getClave() { return this.clave; }
    public void setClave(String clave) { this.clave = clave; }
    public String getNombre() { return this.nombre; }
    public void setNombre(String nombre) { this.nombre = nombre; }
    public String getMarca() { return this.marca; }
    public void setMarca(String marca) { this.marca = marca; }
    public Date getFechaSalida() { return this.fechaSalida; }
    public void setFechaSalida(Date fechaSalida) { this.fechaSalida = fechaSalida; }
    public String getTipo() { return this.tipo; }
    public void setTipo(String tipo) { this.tipo = tipo; }
    public float getPrecio() { return this.precio; }
    public void setPrecio(float precio) { this.precio = precio; }
    public int getExistencia() { return this.existencia; }
    public void setExistencia(int existencia) { this.existencia = existencia; }
    public String getRequisitosHW() { return this.requisitosHW; }
    public void setRequisitosHW(String requisitosHW) { this.requisitosHW = requisitosHW; }
    public String getRequisitosSW() { return this.requisitosSW; }
    public void setRequisitosSW(String requisitosSW) { this.requisitosSW = requisitosSW; }
    public String getDescripcion() { return this.descripcion; }
    public void setDescripcion(String descripcion) { this.descripcion = descripcion; }
    public String getImagen() { return this.imagen; }
    public void setImagen(String imagen) { this.imagen = imagen; }
    public int getBajaLogica() { return this.bajaLogica; }
    public void setBajaLogica(int bajaLogica) { this.bajaLogica = bajaLogica; }

    private static final String COLUMNAS = "clave, nombre, marca, fechaSalida, tipo, precio, existencia, "
            + "requisitosHW, requisitosSW, descripcion, imagen, bajaLogica";

    private void cargar(ResultSet resultado) throws SQLException {
        clave = resultado.getString("clave");
        nombre = resultado.getString("nombre");
        marca = resultado.getString("marca");
        fechaSalida = resultado.getDate("fechaSalida");
        tipo = resultado.getString("tipo");
        precio = resultado.getFloat("precio");
        existencia = resultado.getInt("existencia");
        requisitosHW = resultado.getString("requisitosHW");
        requisitosSW = resultado.getString("requisitosSW");
        descripcion = resultado.getString("descripcion");
        imagen = resultado.getString("imagen");
        bajaLogica = resultado.getInt("bajaLogica");
    }

    public Articulo[] buscarTodos() throws Exception {
        List<Articulo> articulos = new ArrayList<>();
        try (Connection conexion = AccesoDatos.conectar();
             PreparedStatement sentencia = conexion.prepareStatement(
                     "select " + COLUMNAS + " from articulo where bajaLogica = 0");
             ResultSet resultado = sentencia.executeQuery()) {
            while (resultado.next()) {
                Articulo articulo = new Articulo();
                articulo.cargar(resultado);
                articulos.add(articulo);
            }
        }
        return articulos.toArray(new Articulo[0]);
    }

    public boolean buscar() throws Exception {
        if (clave == null || clave.isEmpty()) {
            throw new Exception("Articulo.buscar: error de programación, falta indicar clave");
        }
        try (Connection conexion = AccesoDatos.conectar();
             PreparedStatement sentencia = conexion.prepareStatement(
                     "select " + COLUMNAS + " from articulo where clave = ? and bajaLogica = 0")) {
            sentencia.setString(1, clave);
            try (ResultSet resultado = sentencia.executeQuery()) {
                if (!resultado.next()) return false;
                cargar(resultado);
                return true;
            }
        }
    }

    public int insertar() throws Exception {
        if (imagen == null || imagen.isEmpty()) imagen = clave;
        if (clave == null || clave.isEmpty() || nombre == null || clave.isEmpty()
                || marca == null || marca.isEmpty() || fechaSalida == null
                || tipo == null || tipo.isEmpty() || precio == 0
                || requisitosHW == null || requisitosHW.isEmpty()
                || requisitosSW == null || requisitosSW.isEmpty()
                || descripcion == null || descripcion.isEmpty()
                || imagen == null || imagen.isEmpty() || bajaLogica < 0 || bajaLogica > 1) {
            throw new Exception("Articulo.insertar: error de programación, faltan datos");
        }
        String sql = "insert into articulo (" + COLUMNAS + ") values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0)";
        try (Connection conexion = AccesoDatos.conectar();
             PreparedStatement sentencia = conexion.prepareStatement(sql)) {
            sentencia.setString(1, clave);
            asignarDatos(sentencia, 2);
            return sentencia.executeUpdate();
        }
    }

    public int modificar() throws Exception {
        if (clave == null || clave.isEmpty() || nombre == null || nombre.isEmpty()
                || marca == null || marca.isEmpty() || fechaSalida == null
                || tipo == null || tipo.isEmpty() || precio == 0 || existencia == 0
                || requisitosHW == null || requisitosHW.isEmpty()
                || requisitosSW == null || requisitosSW.isEmpty()
                || descripcion == null || descripcion.isEmpty() || imagen == null || imagen.isEmpty()
                || (bajaLogica < 0 && bajaLogica > 1)) {
            throw new Exception("Articulo.insertar: error de programación, faltan datos");
        }
        String sql = "update articulo set nombre = ?, marca = ?, fechasalida = ?, tipo = ?, precio = ?, "
                + "existencia = ?, requisitosHW = ?, requisitosSW = ?, descripcion = ?, imagen = ?, bajaLogica = ? "
                + "where clave = ?";
        try (Connection conexion = AccesoDatos.conectar();
             PreparedStatement sentencia = conexion.prepareStatement(sql)) {
            asignarDatos(sentencia, 1);
            sentencia.setInt(11, bajaLogica);
            sentencia.setString(12, clave);
            return sentencia.executeUpdate();
        }
    }

    private void asignarDatos(PreparedStatement sentencia, int inicio) throws SQLException {
        sentencia.setString(inicio, nombre);
        sentencia.setString(inicio + 1, marca);
        sentencia.setDate(inicio + 2, new java.sql.Date(fechaSalida.getTime()));
        sentencia.setString(inicio + 3, tipo);
        sentencia.setFloat(inicio + 4, precio);
        sentencia.setInt(inicio + 5, existencia);
        sentencia.setString(inicio + 6, requisitosHW);
        sentencia.setString(inicio + 7, requisitosSW);
        sentencia.setString(inicio + 8, descripcion);
        sentencia.setString(inicio + 9, imagen);
    }

    /** Marca el artículo como dado de baja sin borrar su registro. */
    public int eliminar() throws Exception {
        if (clave == null || clave.isEmpty()) {
            throw new Exception("Articulo.eliminar: error de programación, faltan datos");
        }
        try (Connection conexion = AccesoDatos.conectar();
             PreparedStatement sentencia = conexion.prepareStatement(
                     "update articulo set bajaLogica = 1 where clave = ?")) {
            sentencia.setString(1, clave);
            return sentencia.executeUpdate();
        }
    }

    public boolean isDisponible() {
        return (this.fechaSalida.before(new java.util.GregorianCalendar().getTime()) && this.existencia > 0);
    }
    public boolean isPublicado() {
        return this.fechaSalida.before(new java.util.GregorianCalendar().getTime());
    }

    private String msg = "Apartar";
    private String idChck;

    public String getMsg() {
        if(isDisponible())
            msg = "Agregar al carrito";
        return msg;
    }
    public String getChk() {
        if(isDisponible())
            idChck = "cbCantidad";
        else
            idChck = "cbApartado";
        return idChck;
    }
}
