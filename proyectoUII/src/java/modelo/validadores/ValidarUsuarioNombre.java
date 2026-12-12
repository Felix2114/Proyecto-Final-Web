package modelo.validadores;

import java.util.regex.Matcher;
import java.util.regex.Pattern;
import javax.faces.application.FacesMessage;
import javax.faces.component.UIComponent;
import javax.faces.context.FacesContext;
import javax.faces.validator.FacesValidator;
import javax.faces.validator.Validator;
import javax.faces.validator.ValidatorException;

@FacesValidator("modelo.ValidarUsuarioNombre")
public class ValidarUsuarioNombre implements Validator {
    private boolean error;

    public void validate(FacesContext arg0, UIComponent arg1, Object arg2)
            throws ValidatorException {
        String sNombre = (String)arg2;
        FacesMessage msj  = new FacesMessage();
        Pattern p = Pattern.compile("[a-zA-Z0-9]{3,20}");
        Matcher m = p.matcher(sNombre);
        error = m.matches();
        
        if (!error) {
            msj.setDetail("Formato de nombre incorrecto y sólo se permiten números y letras");
            msj.setSummary("nombre incorrecto");
            msj.setSeverity(FacesMessage.SEVERITY_ERROR);
            throw new ValidatorException(msj);
        }		
    }
}