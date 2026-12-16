package modelo.jbs;
import modelo.Articulo;
import java.io.Serializable;
import jakarta.inject.Named;
import jakarta.enterprise.context.SessionScoped;

@Named("oEdicion")
@SessionScoped
public class EdicionArticulo implements Serializable {
    private String sOpe = "";
    private String claveArticulo = "";
    //private String sDescOpe = "";
    private Articulo oArticulo = new Articulo();
    
    public String almacena() {
        String sRet = "consultarCatalogo";
        int nAfec = 0;
        
        try {
            if (this.sOpe.equals("insertar"))
                nAfec = this.oArticulo.insertar();
            else if (this.sOpe.equals("eliminar"))
                nAfec = this.oArticulo.eliminar();
            else
                nAfec = this.oArticulo.modificar();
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
        if(oArticulo.getClave() == null || oArticulo.getClave().equals("")) {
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
