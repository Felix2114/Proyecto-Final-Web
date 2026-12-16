package modelo.jbs;

import java.io.Serializable;
import java.sql.SQLException;
import java.util.List;
import jakarta.faces.FacesException;
import jakarta.faces.view.ViewScoped;
import jakarta.inject.Named;
import modelo.Articulo;
import modelo.CatalogoArticulos;

/** Filtros y página pertenecen a la vista, no a una variable global o sesión compartida. */
@Named("oCatalogo")
@ViewScoped
public class CatalogoBean implements Serializable {
    private static final long serialVersionUID = 1L;
    private static final int TAMANIO_PAGINA = 10;
    private String nombre = "";
    private String marca = "";
    private String categoria = "";
    private String nombreAplicado = "";
    private String marcaAplicada = "";
    private String categoriaAplicada = "";
    private int pagina = 1;
    private CatalogoArticulos.Pagina resultado;

    public String getNombre() { return nombre; }
    public void setNombre(String valor) { nombre = normalizar(valor); }
    public String getMarca() { return marca; }
    public void setMarca(String valor) { marca = normalizar(valor); }
    public String getCategoria() { return categoria; }
    public void setCategoria(String valor) { categoria = normalizar(valor); }
    private static String normalizar(String valor) { return valor == null ? "" : valor.trim(); }

    private CatalogoArticulos.Pagina resultado() {
        if (resultado == null) {
            try {
                resultado = new CatalogoArticulos().buscar(nombreAplicado, marcaAplicada, categoriaAplicada,
                                                            pagina, TAMANIO_PAGINA);
                pagina = resultado.getNumero();
            } catch (SQLException error) {
                throw new FacesException("No se pudo consultar el catálogo", error);
            }
        }
        return resultado;
    }

    public List<Articulo> getLista() { return resultado().getArticulos(); }
    public long getTotal() { return resultado().getTotal(); }
    public int getPagina() { return resultado().getNumero(); }
    public long getTotalPaginas() { return resultado().getTotalPaginas(); }
    public boolean isPrimera() { return getPagina() <= 1; }
    public boolean isUltima() { return getPagina() >= getTotalPaginas(); }

    private boolean filtrosCambiaron() {
        return !nombre.equals(nombreAplicado) || !marca.equals(marcaAplicada)
                || !categoria.equals(categoriaAplicada);
    }
    private void aplicar() {
        nombreAplicado = nombre;
        marcaAplicada = marca;
        categoriaAplicada = categoria;
        resultado = null;
    }
    public void filtrar() { pagina = 1; aplicar(); }
    public void limpiar() {
        nombre = "";
        marca = "";
        categoria = "";
        filtrar();
    }
    public void anterior() {
        if (filtrosCambiaron()) { filtrar(); return; }
        if (pagina > 1) pagina--;
        resultado = null;
    }
    public void siguiente() {
        if (filtrosCambiaron()) { filtrar(); return; }
        if (pagina < getTotalPaginas() && pagina < Integer.MAX_VALUE) pagina++;
        resultado = null;
    }
}
