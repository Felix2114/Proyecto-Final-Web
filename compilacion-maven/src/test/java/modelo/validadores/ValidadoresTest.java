package modelo.validadores;

import jakarta.faces.validator.FacesValidator;
import jakarta.faces.validator.ValidatorException;
import java.util.GregorianCalendar;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

class ValidadoresTest {
    @Test
    void conservaIdentificadoresUsadosPorLasVistas() {
        assertEquals("modelo.ValidarFechaSalida", ValidarFechaSalida.class.getAnnotation(FacesValidator.class).value());
        assertEquals("modelo.ValidarUsuarioNombre", ValidarUsuarioNombre.class.getAnnotation(FacesValidator.class).value());
        assertEquals("modelo.ValidarUsuarioPsswd", ValidarUsuarioPsswd.class.getAnnotation(FacesValidator.class).value());
    }

    @Test
    void nombreRespetaLongitudYCaracteresHeredados() {
        var validador = new ValidarUsuarioNombre();
        assertDoesNotThrow(() -> validador.validate(null, null, "Ab1"));
        assertDoesNotThrow(() -> validador.validate(null, null, "a".repeat(20)));
        assertThrows(ValidatorException.class, () -> validador.validate(null, null, "ab"));
        assertThrows(ValidatorException.class, () -> validador.validate(null, null, "a".repeat(21)));
        assertThrows(ValidatorException.class, () -> validador.validate(null, null, "abc-1"));
        assertThrows(ValidatorException.class, () -> validador.validate(null, null, "ab c"));
        assertThrows(ValidatorException.class, () -> validador.validate(null, null, "óscar"));
    }

    @Test
    void contrasenaRespetaLongitudYCaracteresHeredados() {
        var validador = new ValidarUsuarioPsswd();
        assertDoesNotThrow(() -> validador.validate(null, null, "Ab1234"));
        assertDoesNotThrow(() -> validador.validate(null, null, "a".repeat(12)));
        assertThrows(ValidatorException.class, () -> validador.validate(null, null, "12345"));
        assertThrows(ValidatorException.class, () -> validador.validate(null, null, "a".repeat(13)));
        assertThrows(ValidatorException.class, () -> validador.validate(null, null, "clave-1"));
        assertThrows(ValidatorException.class, () -> validador.validate(null, null, "123 456"));
    }

    @Test
    void fechaConservaLaComprobacionExistenteDelFormato() {
        var validador = new ValidarFechaSalida();
        assertDoesNotThrow(() -> validador.validate(null, null, new GregorianCalendar(2024, 1, 29).getTime()));
        assertThrows(ValidatorException.class,
                () -> validador.validate(null, null, new GregorianCalendar(10000, 0, 1).getTime()));
    }

    @Test
    void fechaAceptaDiaBisiestoYTransicionDeAnio() {
        var validador = new ValidarFechaSalida();
        assertDoesNotThrow(() -> validador.validate(null, null, new GregorianCalendar(2020, 1, 29).getTime()));
        assertDoesNotThrow(() -> validador.validate(null, null, new GregorianCalendar(2020, 11, 31).getTime()));
        assertDoesNotThrow(() -> validador.validate(null, null, new GregorianCalendar(2021, 0, 1).getTime()));
    }
}
