package modelo.jbs;

import modelo.Usuario;
import java.io.Serializable;
import javax.faces.bean.ManagedBean;
import javax.faces.bean.RequestScoped;
import javax.faces.context.FacesContext;
import javax.servlet.http.HttpSession;
import modelo.Cliente;

@ManagedBean(name="oLogin")
@RequestScoped
public class LoginJB implements Serializable {
    private static final long serialVersionUID = 1L;
    private String cve;
    private String pwd;

    public String getCve(){return cve;}
    public void setCve(String value){cve = value;}
    public String getPwd(){return pwd;}
    public void setPwd(String value){pwd = value;}

    public String login() {
        FacesContext facesContext = FacesContext.getCurrentInstance();
        Usuario oUsu = new Cliente();
        String sRet = "index";
        Identificado oIdentificado;

        oUsu.setClave(cve);
        oUsu.setPsswd(pwd);
        try {
            if(oUsu.buscarCvePwd()) {
                oIdentificado = new Identificado();
                oIdentificado.setUsuario(oUsu);
                HttpSession session = (HttpSession)facesContext.getExternalContext().getSession(false);
                session.setAttribute("oIdentificado", oIdentificado);
            } else {
                oUsu = new Usuario();
                oUsu.setClave(cve);
                oUsu.setPsswd(pwd);
                if (oUsu.buscarCvePwd()){
                    oIdentificado = new Identificado();
                    oIdentificado.setUsuario(oUsu);
                    HttpSession session = (HttpSession)facesContext.getExternalContext().getSession(false);
                    session.setAttribute("oIdentificado", oIdentificado);
                } else {
                    sRet = "failure";
                }
            }
        } catch(Exception e) {
            sRet = "error";
            e.printStackTrace();
        }
        return sRet;
    }
    public String logout(){
        FacesContext facesContext = FacesContext.getCurrentInstance();
        HttpSession session =
        (HttpSession)facesContext.getExternalContext().
        getSession(false);
        if (session != null){
            session.invalidate();
        }
        return "index";
    }
}
