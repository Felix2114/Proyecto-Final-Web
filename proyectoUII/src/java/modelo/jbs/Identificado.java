package modelo.jbs;

import modelo.Usuario;
import modelo.Cliente;
import java.io.Serializable;
import javax.faces.bean.ManagedBean;
import javax.faces.bean.SessionScoped;

@ManagedBean(name="oIdentificado")
@SessionScoped
public class Identificado implements Serializable{
    private static final long serialVersionUID = 1L;
    private Usuario oUsu;

    public Usuario getUsuario(){return oUsu;}
    public void setUsuario(Usuario value){oUsu = value;}
    
    public boolean isIdentificado() {
        return oUsu == null?false:true;
    }
    
    public boolean isCliente() {
        if(oUsu != null && oUsu instanceof Cliente)
            return true;
        else
            return false;
    }
    public boolean isAdministrador() {
        if(oUsu != null && !(oUsu instanceof Cliente))
            return true;
        else
            return false;
    }
}
