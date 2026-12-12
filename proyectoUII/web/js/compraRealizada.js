function formaPago(value) {
    var tdE = document.getElementById('formaPago');
    if(value == 'credito' && document.getElementById('tTarjetaC') == null) {
        var tr;
        var td;
        var text;
        var table = document.createElement('table');
        var p;
        table.setAttribute('border', 1);
        table.id = 'tTarjetaC';

        tr = document.createElement('tr');
        td = document.createElement('td');
        td.setAttribute('class','txtTexto');
        td.innerHTML = 'M&eacute;todo de pago';
        tr.appendChild(td);
        table.appendChild(tr);
        td = document.createElement('td');
        td.setAttribute('colspan', 2);
        //td.setAttribute('align', 'right');
        td.setAttribute('align', 'left');
        var select = document.createElement('select');
        select.name='sTarjeta';
        select.id='sTarjeta';
        select.setAttribute('class', 'fondoS');
        var option = document.createElement('option');
        option.value='visa';
        option.innerHTML='Visa';
        option.setAttribute('class', 'fondoO');
        select.appendChild(option);
        option = document.createElement('option');
        option.value='masterCard';
        option.innerHTML='Master Card';
        option.setAttribute('class', 'fondoO');
        select.appendChild(option);
        var option = document.createElement('option');
        option.value='americanExpress';
        option.innerHTML='American Express';
        option.setAttribute('class', 'fondoO');
        select.appendChild(option);
        td.appendChild(select);
        tr.appendChild(td);
        table.appendChild(tr);

        /* Avisos primera linea*/
        tr = document.createElement('tr');
        td = document.createElement('td');
        p = document.createElement('p');
        p.id='avisoNumT';
        td.appendChild(p);
        tr.appendChild(td);
        td = document.createElement('td');
        p = document.createElement('p');
        p.id='avisoFechaT';
        td.appendChild(p);
        tr.appendChild(td);
        td = document.createElement('td');
        p = document.createElement('p');
        p.id='avisoCodigoT';
        td.appendChild(p);
        tr.appendChild(td);
        table.appendChild(tr);

        tr = document.createElement('tr');
        td = document.createElement('td');
        td.innerHTML = 'N&uacute;mero de tarjeta';
        td.setAttribute('class','txtTexto');
        tr.appendChild(td);
        td = document.createElement('td');
        td.setAttribute('class','txtTexto');
        td.innerHTML = 'Fecha de caducidad y c&oacute;digo de seguridad';
        td.setAttribute('colspan', 3);
        tr.appendChild(td);
        table.appendChild(tr);

        tr = document.createElement('tr');
        td = document.createElement('td');
        text = document.createElement('input');
        text.name='txtNumT';
        text.id='txtNumT';
        text.type='text';
        text.setAttribute('class', 'fondoT3');
        td.appendChild(text);
        tr.appendChild(td);
        table.appendChild(tr);

        td = document.createElement('td');
        text.setAttribute('class', 'fondoT3');
        td.setAttribute('align', 'center');
        select = document.createElement('select');
        select.name='sMes';
        select.id='sMes';
        select.setAttribute('class', 'fondoS');
        option = document.createElement('option');
        option.value='--';
        option.innerHTML='--';
        option.setAttribute('class', 'fondoO');
        select.appendChild(option);
        for(var i = 0; i < 12; i++) {
            option = document.createElement('option');
            option.value=i;
            option.innerHTML=((i+1)<10?'0'+(i+1):(i+1));
            option.setAttribute('class', 'fondoO');
            select.appendChild(option);
        }
        td.appendChild(select);
        td.innerHTML += '<pre style="display:inline">    </pre>';
        //td.innerHTML += ' ';

        select = document.createElement('select');
        select.name='sAnno';
        select.id='sAnno';
        select.setAttribute('class', 'fondoS');
        option = document.createElement('option');
        var date = new Date();
        option.value='----';
        option.innerHTML='----';
        option.setAttribute('class', 'fondoO');
        select.appendChild(option);
        for(i = date.getFullYear(); i < date.getFullYear()+10; i++) {
            option = document.createElement('option');
            option.value=i;
            option.innerHTML=i;
            option.setAttribute('class', 'fondoO');
            select.appendChild(option);
        }
        td.appendChild(select);
        tr.appendChild(td);

        td = document.createElement('td');
        text = document.createElement('input');
        text.name='sCodigo';
        text.id='sCodigo';
        text.setAttribute('size', 4);
        text.type='text';
        text.setAttribute('class', 'fondoT3');
        td.appendChild(text);
        tr.appendChild(td);

        tr = document.createElement('tr');
        td = document.createElement('td');
        td.setAttribute('class','txtTexto');
        td.innerHTML = 'Informaci&oacute;n de facturaci&oacute;n';
        td.setAttribute('colspan', 4);
        tr.appendChild(td);
        table.appendChild(tr);

        /* Avisos segunda linea*/
        tr = document.createElement('tr');
        td = document.createElement('td');
        p = document.createElement('p');
        p.id='avisoNomT';
        td.appendChild(p);
        tr.appendChild(td);
        td = document.createElement('td');
        p = document.createElement('p');
        p.id='avisoApPT';
        td.appendChild(p);
        tr.appendChild(td);
        td = document.createElement('td');
        p = document.createElement('p');
        p.id='avisoLocT';
        td.appendChild(p);
        tr.appendChild(td);
        table.appendChild(tr);

        tr = document.createElement('tr');
        td = document.createElement('td');
        td.setAttribute('class','txtTexto');
        td.innerHTML = 'Nombre';
        tr.appendChild(td);
        table.appendChild(tr);
        td = document.createElement('td');
        td.setAttribute('class','txtTexto');
        td.innerHTML = 'Primer apellido';
        tr.appendChild(td);
        td = document.createElement('td');
        td.setAttribute('class','txtTexto');
        td.innerHTML = 'Localidad';
        td.setAttribute('colspan', 2);
        tr.appendChild(td);
        tr = document.createElement('tr');
        td = document.createElement('td');
        text = document.createElement('input');
        text.name='sNomT';
        text.id='sNomT';
        text.type='text';
        text.setAttribute('class', 'fondoT3');
        td.appendChild(text);
        tr.appendChild(td);
        td = document.createElement('td');
        text = document.createElement('input');
        text.name='sApPT';
        text.id='sApPT';
        text.type='text';
        text.setAttribute('class', 'fondoT3');
        td.appendChild(text);
        tr.appendChild(td);
        td = document.createElement('td');
        td.setAttribute('colspan', 2);
        text = document.createElement('input');
        text.name='sLocT';
        text.id='sLocT';
        text.type='text';
        text.setAttribute('class', 'fondoT3');
        td.appendChild(text);
        tr.appendChild(td);
        table.appendChild(tr);

        /* Avisos tercera linea*/
        tr = document.createElement('tr');
        td = document.createElement('td');
        p = document.createElement('p');
        p.id='avisoDirT';
        td.appendChild(p);
        tr.appendChild(td);
        td = document.createElement('td');
        p = document.createElement('p');
        p.id='avisoCPT';
        td.appendChild(p);
        tr.appendChild(td);
        td = document.createElement('td');
        p = document.createElement('p');
        p.id='avisoTelT';
        td.appendChild(p);
        tr.appendChild(td);
        table.appendChild(tr);

        tr = document.createElement('tr');
        td = document.createElement('td');
        td.setAttribute('class','txtTexto');
        td.innerHTML = 'Direcci&oacute;n de facturaci&oacute;n';
        tr.appendChild(td);
        td = document.createElement('td');
        td.setAttribute('class','txtTexto');
        td.innerHTML = 'C&oacute;digo postal';
        tr.appendChild(td);
        td = document.createElement('td');
        td.setAttribute('class','txtTexto');
        td.innerHTML = 'Tel&eacute;fono';
        td.setAttribute('colspan', 2);
        tr.appendChild(td);
        table.appendChild(tr);

        tr = document.createElement('tr');
        td = document.createElement('td');
        text = document.createElement('input');
        text.name='sDirF';
        text.id='sDirF';
        text.type='text';
        text.setAttribute('class', 'fondoT3');
        td.appendChild(text);
        tr.appendChild(td);
        td = document.createElement('td');
        text = document.createElement('input');
        text.name='sCPT';
        text.id='sCPT';
        text.type='text';
        text.setAttribute('class', 'fondoT3');
        td.appendChild(text);
        tr.appendChild(td);
        td = document.createElement('td');
        td.setAttribute('colspan', 2);
        text = document.createElement('input');
        text.name='sTel';
        text.id='sTel';
        text.type='text';
        text.setAttribute('class', 'fondoT3');
        td.appendChild(text);
        tr.appendChild(td);
        table.appendChild(tr);
        tdE.appendChild(table);
    } else {
        if(document.getElementById('tTarjetaC') != null) {
            tdE.removeChild(document.getElementById('tTarjetaC'));
        }
    }
}
function validar(){
    var bndT = 1;
    var bnd = validarCalle() &
        validarNumE() &
        validarColonia() &
        validarCiudad() &
        validarEstado() &
        validarCP();
    if(document.getElementById('opFormaPago').value == 'credito') {
        bndT = validarTarjeta();
        if(bnd == 0 && bndT == 0) {
            return false;
        } else {
            return true;
        }
    }
    if(bnd == 0) {
        return false;
    } else {
        return true;
    }
}
function validarCalle(){
    var n = document.getElementById('txtCalle').value;
    var p = document.getElementById('avisoCalle');
    if(n.length == 0) {
        p.innerHTML = '* Debe haber un nombre de calle';
        return false;
    } else if(p.innerHTML != '') {
        p.innerHTML = '';
        return true;
    }
    return true;
}
function validarNumE() {
    var n = document.getElementById('txtNumE').value;
    var p = document.getElementById('avisoNumE');
    if(n.length == 0) {
        p.innerHTML = '* Debe haber un n&uacute;mero exterior';
        return false;
    } else if(p.innerHTML != '') {
        p.innerHTML = '';
        return true;
    }
    return true;
}
function validarColonia(){
    var n = document.getElementById('txtColonia').value;
    var p = document.getElementById('avisoColonia');
    if(n.length == 0) {
        p.innerHTML = '* Debe haber una colonia';
        return false;
    } else if(p.innerHTML != '') {
        p.innerHTML = '';
        return true;
    }
    return true;
}
function validarCiudad() {
    var n = document.getElementById('txtCiudad').value;
    var p = document.getElementById('avisoCiudad');
    if(n.length == 0) {
        p.innerHTML = '* Debe haber una ciudad';
        return false;
    } else if(p.innerHTML != '') {
        p.innerHTML = '';
        return true;
    }
    return true;
}
function validarEstado() {
    var n = document.getElementById('txtEdo').value;
    var p = document.getElementById('avisoEdo');
    if(n.length == 0) {
        p.innerHTML = '* Debe haber un estado';
        return false;
    } else if(p.innerHTML != '') {
        p.innerHTML = '';
        return true;
    }
    return true;
}
function validarCP() {
    var n = document.getElementById('txtCP').value;
    var p = document.getElementById('avisoCP');
    er = /^[0-9]{5}$/;
    if(!n.match(er)) {
        p.innerHTML = '* S&oacute;lo cinco n&uacute;meros';
        return false;
    } else if(n.length != 0 && p.innerHTML != '') {
        p.innerHTML = '';
        return true;
    }
    return true;
}

/* VALIDAR TARJETA DE CREDITO */
function validarTarjeta() {
    return validarNumT() &
        validarFechaT() &
        validarCodigo() &
        validarNombre('nom') &
        validarNombre('app') &
        validarLocalidadT() &
        validarDirF() &
        validarCPT() &
        validarTel();
}
function validarNumT() {
    var n = document.getElementById('txtNumT').value;
    var p = document.getElementById('avisoNumT');
    er = /^\d{10}$/;
    if(!n.match(er)) {
        p.innerHTML = '* Diez d&iacute;gitos requeridos';
        return false
    } else if(n.length != 0 && p.innerHTML != '') {
        p.innerHTML = '';
        return true;
    }
    return true;
}
function validarFechaT() {
    var mes = document.getElementById('sMes').value;
    var anno = document.getElementById('sAnno').value;
    var p = document.getElementById('avisoFechaT');
    var date = new Date();
    if(mes == '--' || anno == '----') {
        p.innerHTML = '* Caducidad Requerida';
        return false;
    } else if(!isNaN(parseInt(mes)) && !isNaN(parseInt(anno))) {
        if(parseInt(anno) == date.getFullYear() &&
            parseInt(mes) <= date.getMonth()){
                p.innerHTML = '* Tarjeta caducada';
                return false;
            } else if(p.innerHTML != '') {
                p.innerHTML = '';
                return true;
            }
    } else if(p.innerHTML != '') {
        p.innerHTML = '';
        return true;
    }
    return true;
}
function validarCodigo() {
    var n = document.getElementById('sCodigo').value;
    var p = document.getElementById('avisoCodigoT');
    er = /^\d{3,4}$/;
    if(!n.match(er)) {
        p.innerHTML = '* S&oacute;lo d&iacute;gitos';
        return false;
    } else if(n.length == 4 && document.getElementById('sTarjeta').value != 'americanExpress') {
        p.innerHTML = '* Se requieren tres d&iacute;gitos';
        return false;
    }  else if(n.length == 3 && document.getElementById('sTarjeta').value == 'americanExpress') {
        p.innerHTML = '* Se requieren cuatro d&iacute;gitos';
        return false;
    } else if(n.length != 0 && p.innerHTML != '') {
        p.innerHTML = '';
        return true;
    }
    return true;
}
function validarNombre(tipo) {
    var n;
    var p = '';
    if(tipo == 'nom') {
        n = document.getElementById('sNomT').value;
        p = document.getElementById('avisoNomT');
        if(n.length == 0) {
            p.innerHTML = '* Nombre requerido';
            return false;
        }
    } else if(tipo == 'app') {
        n = document.getElementById('sApPT').value;
        p = document.getElementById('avisoApPT');
        if(n.length == 0) {
            p.innerHTML = '* Apellido paterno requerido';
            return false;
        }
    }
    er = /^[a-zA-Z]+$/;
    if(n.length > 0 && !n.match(er)) {
        p.innerHTML = '* S&oacute;lo letras';
        return false;
    } else if(n.length != 0 && p.innerHTML != '') {
        p.innerHTML = '';
        return true;
    }
    return true;
}
function validarLocalidadT() {
    var n = document.getElementById('sLocT').value;
    var p = document.getElementById('avisoLocT');
    if(n.length == 0) {
        p.innerHTML = '* Localidad requerida';
        return false;
    } else if(n.length != 0 && p.innerHTML != '') {
        p.innerHTML = '';
        return true;
    }
    return true;
}
function validarDirF() {
    var n = document.getElementById('sDirF').value;
    var p = document.getElementById('avisoDirT');
    er = /^[a-zA-Z]+[a-zA-Z1-9]*$/;
    if(!n.match(er)) {
        p.innerHTML = '* Direcci&oacute;n requerida';
        return false;
    } else if(n.length != 0 && p.innerHTML != '') {
        p.innerHTML = '';
        return true;
    }
    return true;
}
function validarCPT() {
    var n = document.getElementById('sCPT').value;
    var p = document.getElementById('avisoCPT');
    er = /^[0-9]{5}$/;
    if(!n.match(er)) {
        p.innerHTML = '* S&oacute;lo cinco n&uacute;meros';
        return false;
    } else if(n.length != 0 && p.innerHTML != '') {
        p.innerHTML = '';
        return true;
    }
    return true;
}
function validarTel() {
    var n = document.getElementById('sTel').value;
    var p = document.getElementById('avisoTelT');
    er = /^[0-9]{10}$/;
    if(!n.match(er)) {
        p.innerHTML = '* S&oacute;lo diez n&uacute;meros';
        return false;
    } else if(n.length != 0 && p.innerHTML != '') {
        p.innerHTML = '';
        return true;
    }
    return true;
}