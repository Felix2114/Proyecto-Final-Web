package modelo.validadores;

import java.util.regex.Matcher;
import java.util.regex.Pattern;
import javax.faces.application.FacesMessage;
import javax.faces.component.UIComponent;
import javax.faces.context.FacesContext;
import javax.faces.validator.FacesValidator;
import javax.faces.validator.Validator;
import javax.faces.validator.ValidatorException;

@FacesValidator("modelo.ValidarFechaSalida")
public class ValidarFechaSalida implements Validator{
    private boolean error;

    public void validate(FacesContext arg0, UIComponent arg1, Object arg2)
            throws ValidatorException {
        String sFechaSalida = new java.text.SimpleDateFormat("yyyy-MM-dd").format((java.util.Date)arg2);
        FacesMessage msj  = new FacesMessage();
        Pattern p = Pattern.compile("[0-9]{4}-[0-9]{2}-[0-9]{2}");
        Matcher m = p.matcher(sFechaSalida);
        error = m.matches();
        
        if (!error) {
            msj.setDetail("La fecha no es correcta");
            msj.setSummary("fecha incorrecta");
            msj.setSeverity(FacesMessage.SEVERITY_ERROR);
          throw new ValidatorException(msj);
        }		
    }
}