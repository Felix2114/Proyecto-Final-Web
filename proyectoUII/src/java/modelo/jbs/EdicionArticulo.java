package modelo.jbs;
import modelo.Articulo;
import java.io.Serializable;
import jakarta.inject.Named;
import jakarta.inject.Inject;
import jakarta.faces.context.FacesContext;
import jakarta.faces.FacesException;
import java.io.IOException;
import jakarta.enterprise.context.SessionScoped;

@Named("oEdicion")
@SessionScoped
public class EdicionArticulo implements Serializable {
    @Inject
    private Identificado identificado;

    private String sOpe = "";
    private String claveArticulo = "";
    //private String sDescOpe = "";
    private Articulo oArticulo = new Articulo();

    public String almacena() {
        // También se valida aquí: Faces puede navegar internamente desde el catálogo
        // sin que la petición atraviese el filtro de la URL de edición.
        if (identificado == null || !identificado.isAdministrador()) {
            FacesContext contexto = FacesContext.getCurrentInstance();
            if (contexto != null) {
                try {
                    contexto.getExternalContext().responseSendError(403, "Acceso restringido");
                    contexto.responseComplete();
                } catch (IOException error) {
                    throw new FacesException(error);
                }
            }
            return null;
        }
        String sRet = "consultarCatalogo";
        int nAfec = 0;

        try {
            if (this.sOpe.equals("insertar"))
                nAfec = this.oArticulo.insertar();
            else if (this.sOpe.equals("eliminar"))
                nAfec = this.oArticulo.eliminar();
            else if (this.sOpe.equals("modificar"))
                nAfec = this.oArticulo.modificar();
            else
                return "failure";
            if (nAfec <1)
                sRet = "failure";
            sOpe = "";
            claveArticulo = "";
            oArticulo = new Articulo();
        } catch(Exception e) {
            sRet = "error";
            e.printStackTrace();
        }
        return sRet;
    }

    public void setArticulo(Articulo oArticulo) {
        this.oArticulo = oArticulo;
    }
    public Articulo getArticulo() {
        if (claveArticulo != null && !claveArticulo.isEmpty()
                && (oArticulo.getClave() == null || oArticulo.getClave().isEmpty())) {
            try {
                oArticulo.setClave(claveArticulo);
                oArticulo.buscar();
            } catch(Exception e){
                e.printStackTrace();
            }
        }
        return oArticulo;
    }

    public String getDescOpe() {
    String sRet="Agregar";
        if (this.sOpe.equals("eliminar"))
            sRet = "Eliminar";
        else if (this.sOpe.equals("modificar"))
            sRet = "Modificar";
        return sRet;
    }
    public String getOpe() { return sOpe; }
    public void setOpe(String sOpe) {
        this.sOpe = sOpe;
        if ("insertar".equals(sOpe)) {
            claveArticulo = "";
            oArticulo = new Articulo();
        }
    }
    public String getClaveArticulo(){ return claveArticulo; }
    public void setClaveArticulo(String pclave) {
        this.claveArticulo = pclave;
        this.oArticulo = new Articulo();
    }
}
