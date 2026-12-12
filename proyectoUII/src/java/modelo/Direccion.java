package modelo;

public class Direccion {
    private String calle;
    private String numExt;
    private String numInt;
    private String colonia;
    private String ciudad;
    private String estado;
    private String codigopostal;

    public String getCalle() { return this.calle; }
    public void setCalle(String calle) { this.calle = calle; }
    public String getNumExt() { return this.numExt; }
    public void setNumExt(String numExt) { this.numExt = numExt; }
    public String getNumInt() { return this.numInt; }
    public void setNumInt(String numInt) { this.numInt = numInt; }
    public String getColonia() { return this.colonia; }
    public void setColonia(String colonia) { this.colonia = colonia; }
    public String getCiudad() { return this.ciudad; }
    public void setCiudad(String ciudad) { this.ciudad = ciudad; }
    public String getEstado() { return this.estado; }
    public void setEstado(String estado) { this.estado = estado; }
    public String getCodigopostal() { return this.codigopostal; }
    public void setCodigopostal(String codigopostal) { this.codigopostal = codigopostal; }
}