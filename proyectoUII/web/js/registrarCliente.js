function validar(txtNick, txtPsswd1, txtPsswd2, txtNom, txtApP, txtApM, txtTel, txtCel, txtCorreoE) {
    var bnd = validarNick(txtNick) &
        validarPsswd(txtPsswd1, txtPsswd2) &
        validarNombre(txtNom, 'nom') &
        validarNombre(txtApP, 'app') &
        validarNombre(txtApM, 'apm') &
        validarTel(txtTel) &
        validarCel(txtCel) &
        validarCorreoE(txtCorreoE);
    if( bnd == 0)
        return false;
    else {
        return true;
    }
}
function validarNick(n){
    var p = document.getElementById('avisoNick');
    er = /^[a-zA-Z]+$/;
    if(n.length == 0) {
        p.innerHTML = '* Debe haber un nombre de cuenta';
        return false;
    } else if(!n.match(er)) {
        p.innerHTML = '* S&oacute;lo letras';
        return false;
    } else if(p.innerHTML != '') {
        p.innerHTML = '';
        return true;
    }
    return true;
}
function validarPsswd(n1, n2){
    var p = document.getElementById('avisoPsswd');
    er = /(?!^[0-9]*$)(?!^[a-zA-Z]*$)^([a-zA-Z0-9]{6,12})$/;
    if(n1 != n2) {
        p.innerHTML = '* Las claves no coinciden';
        return false
    } else if(n1.length == 0 || n2.length == 0) {
        p.innerHTML = '* Las claves no pueden estar vac&iacute;as';
        return false;
    } else if(!n1.match(er) && !n2.match(er)) {
        p.innerHTML = '* La longitud del campo debe ser de entre 6 a 12 caracteres y debe contener n&uacute;meros y letras';
        return false;
    } else if(p.innerHTML != '') {
        p.innerHTML = '';
        return true;
    }
    return true;
}
function validarNombre(n, tipo) {
    var p = '';
    if(tipo == 'nom') {
        p = document.getElementById('avisoNom');
        if(n.length == 0) {
            p.innerHTML = '* Debe existir un nombre';
        }
    } else if(tipo == 'app') {
        p = document.getElementById('avisoApP');
        if(n.length == 0) {
            p.innerHTML = '* Debe existir un apellido paterno';
        }
    } else if(tipo == 'apm'){
        p = document.getElementById('avisoApM');
        if(n.length == 0) {
            p.innerHTML = '* Debe existir un apellido materno';
        }
    }
    er = /^[a-zA-Z]+$/;
    if(n.length > 0 && !n.match(er)) {
        p.innerHTML = '* S&oacute;lo se permiten letras';
        return false;
    } else if(n.length != 0 && p.innerHTML != '') {
        p.innerHTML = '';
        return true;
    }
    return true;
}
function validarTel(n) {
    var p = document.getElementById('avisoTel');
    er = /^[0-9]{10}$/;
    if(!n.match(er)) {
        p.innerHTML = '* Campo obligatorio con longitud de diez caracteres num&eacute;ricos';
        return false;
    } else if(p.innerHTML != '') {
        p.innerHTML = '';
        return true;
    }
    return true;
}
function validarCel(n) {
    var p = document.getElementById('avisoCel');
    er = /^[0-9]{10}$/;
    if(n.length != 0 && !n.match(er)) {
        p.innerHTML = '* La longitud debe ser de diez caracteres num&eacute;ricos';
        return false;
    } else if(p.innerHTML != '') {
        p.innerHTML = '';
        return true;
    }
    return true;
}
function validarCorreoE(n) {
    var p = document.getElementById('avisoCorreoE');
    er = /[\w-\.]{3,}@([\w-]{2,}\.)*([\w-]{2,}\.)[\w-]{2,4}/
    if(!n.match(er)) {
        p.innerHTML = '* Se debe especificar un correo electr&oacute;nico';
        return false;
    } else if(p.innerHTML != '') {
        p.innerHTML = '';
        return true;
    }
    return true;
}