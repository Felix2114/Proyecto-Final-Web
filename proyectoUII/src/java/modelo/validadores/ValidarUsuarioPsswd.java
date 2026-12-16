package modelo.validadores;

import java.util.regex.Matcher;
import java.util.regex.Pattern;
import jakarta.faces.application.FacesMessage;
import jakarta.faces.component.UIComponent;
import jakarta.faces.context.FacesContext;
import jakarta.faces.validator.FacesValidator;
import jakarta.faces.validator.Validator;
import jakarta.faces.validator.ValidatorException;

@FacesValidator("modelo.ValidarUsuarioPsswd")
public class ValidarUsuarioPsswd implements Validator<Object> {
    private boolean error;

    @Override
    public void validate(FacesContext arg0, UIComponent arg1, Object arg2)
            throws ValidatorException {
        String sNombre = (String)arg2;
        FacesMessage msj  = new FacesMessage();
        Pattern p = Pattern.compile("[a-zA-Z0-9]{6,12}");
        Matcher m = p.matcher(sNombre);
        error = m.matches();
        
        if (!error) {
            msj.setDetail("Formato de contraseña incorrecto y sólo se permiten números y letras");
            msj.setSummary("contraseña incorrecta");
            msj.setSeverity(FacesMessage.SEVERITY_ERROR);
            throw new ValidatorException(msj);
        }		
    }
}