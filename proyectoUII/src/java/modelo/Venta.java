package modelo;

import java.util.ArrayList;
import java.util.Date;

public class Venta {
    private Date fecha;
    private boolean apartado;
    private String claveVenta;
    public ArrayList<Articulo> articulos = new ArrayList<Articulo>();
    public Cliente cliente;

    public void setFecha(Date fecha) { this.fecha = fecha; }
    public Date getFecha() { return this.fecha; }
    public void setApartado(boolean apartado) { this.apartado = apartado; }
    public boolean getApartado() { return this.apartado; }
    public void setClaveVenta(String claveVenta) { this.claveVenta = claveVenta; }
    public String getClaveVenta() { return this.claveVenta; }
    public void setArticulos(ArrayList<Articulo> articulos) { this.articulos = articulos; }
    public ArrayList<Articulo> getArticulos() { return this.articulos; }
    public void setCliente(Cliente cliente) { this.cliente = cliente; }
    public Cliente getCliente() { return this.cliente; }
}