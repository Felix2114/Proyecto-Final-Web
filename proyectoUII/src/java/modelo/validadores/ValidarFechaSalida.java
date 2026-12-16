package modelo.validadores;

import java.util.regex.Matcher;
import java.util.regex.Pattern;
import jakarta.faces.application.FacesMessage;
import jakarta.faces.component.UIComponent;
import jakarta.faces.context.FacesContext;
import jakarta.faces.validator.FacesValidator;
import jakarta.faces.validator.Validator;
import jakarta.faces.validator.ValidatorException;

@FacesValidator("modelo.ValidarFechaSalida")
public class ValidarFechaSalida implements Validator<Object>{
    private boolean error;

    @Override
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