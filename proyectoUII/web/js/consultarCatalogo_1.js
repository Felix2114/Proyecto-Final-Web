function validarFechas() {
    var bnd = true;
    var nIndex = 0;
    var dFechaHoy = new Date();
    while(bnd) {
        var dFechaEstablecida = obtenerFecha(document.getElementById('dFecha' + nIndex).innerHTML);
        if(document.getElementById('dFecha' + nIndex) == null) {
            bnd = false;
        }
        if((dFechaHoy < dFechaEstablecida)) {
            document.getElementById('dFecha' + nIndex).innerHTML += '<br/><p style="color:red">* El producto a&uacute;n no sale a la venta</p>';
        }
        nIndex++;
    }
}
function validarInicio() {
    var i = 0;
    var bnd = true;
    while(bnd) {
        if(document.getElementById('nExistencia' + i) == null) {
            bnd = false;
            break;
        } else if(document.getElementById('nExistencia' + i).innerHTML >= 0) {
            validarExistencia(i);
        }
        i++;
    }
}
function validarExistencia(nIndex) {
    var n = parseInt(document.getElementById('nExistencia' + nIndex).innerHTML);
    var dFechaHoy = new Date();
    var dFechaEstablecida = obtenerFecha(document.getElementById('dFecha' + nIndex).innerHTML);
    if(!isNaN(n)) {
        //alert((dFechaHoy < dFechaEstablecida));
        if(n < 1 || (dFechaHoy < dFechaEstablecida)) {
            crearCheckBox('Apartar', 'cbApartado', nIndex);
        } else {
            crearCheckBox('Agregar al carrito', 'cbCompra', nIndex);
        }
    }
}
function obtenerFecha(dFecha) {
    dFecha = dFecha.substring(0,10);
    er = /^\d{4}-\d{2}-\d{2}$/;
    if(dFecha.match(er)) {
        var anno = parseInt(dFecha.substring(0,4));
        var mes = parseInt(dFecha.substring(5,7));
        var dia = parseInt(dFecha.substring(8,10));
        var date = new Date(anno, mes, dia);
        return date;
    }
    return false;
}
function crearCheckBox(txtTexto, chkbxNombre, nIndex) {
    var salida=document.getElementById('chSeleccion' + nIndex);
    var checkbox=document.createElement('input');
    checkbox.type='checkbox';
    checkbox.name=chkbxNombre + nIndex;
    checkbox.id='checkbox' + nIndex;
    checkbox.checked = 0;

    var hidden=document.createElement('input');
    hidden.type='hidden';
    hidden.name='hClave' + nIndex;
    hidden.value=document.getElementById('txtClave' + nIndex).innerHTML;
    hidden.id='hClave' + nIndex;

    var text=document.createElement('input');
    text.type='text';
    text.setAttribute('class', 'fondo2');
    text.name='nCantidad' + nIndex;
    text.id='nCantidad' + nIndex;
    text.value='0';
    salida.appendChild(document.createTextNode('Cantidad:'));
    salida.appendChild(text);
    salida.appendChild(checkbox);
    salida.appendChild(hidden);
    salida.appendChild(document.createTextNode(txtTexto));
}
function sumarPrecio(nIndex) {
    var sAux = document.getElementById('fPrecio' + nIndex).innerHTML;
    var sPrecio = '';
    var fPrecio = 0.0;
    for(var i = 0; i < sAux.length; i++) {
        if((sAux.charAt(i)).match(/^\d$/) || sAux.charAt(i) == '.') {
            sPrecio += sAux.charAt(i);
        }
    }
    if(document.getElementById('checkbox' + nIndex).checked) {
        fPrecio += (parseFloat(sPrecio) * parseInt(document.getElementById('nCantidad' + nIndex).value));

    }
    return fPrecio;
}
function validarCantidad() {
    var nIndex = 0;
    var fPrecio = 0.0;
    var bnd = true;
    while(bnd) {
        if(document.getElementById('nCantidad' + nIndex) == null) {
            bnd = false;
            break;
        }
        var nCantidad = parseInt(document.getElementById('nCantidad' + nIndex).value);
        if(!isNaN(document.getElementById('nCantidad' + nIndex).value)){
            if(nCantidad > 0) {
                fPrecio += sumarPrecio(nIndex);
            }
        } else {
            document.getElementById('nCantidad' + nIndex).value = 0;
        }
        nIndex++;
    }
    if(fPrecio > 0) {
        var productosApartados = '';
        var productosComprados = '';
        var i = 0;
        bnd = true;
        while(bnd) {
            if(document.getElementById('checkbox' + i) == null) {
                break;
            }
            nCantidad = parseInt(document.getElementById('nCantidad' + i).value);
            var checkbox = document.getElementById('checkbox' + i);
            if(document.getElementById('checkbox' + i) != null) {
                if(checkbox.name == 'cbApartado' + i && checkbox.checked) {
                    productosApartados += '\n' + document.getElementById('txtClave' + i).innerHTML;
                } else if(checkbox.name == 'cbCompra' + i && checkbox.checked) {
                    if(nCantidad > 0 && nCantidad <= document.getElementById('nExistencia' + i).innerHTML) {
                        productosComprados += '\n' + document.getElementById('txtClave' + i).innerHTML;
                    } else {
                        productosApartados += '\n' + document.getElementById('txtClave' + i).innerHTML;
                    }
                }
            }
            i++;
        }
        var fPrecioTotal = fPrecio + 130;
        var cad = 'El costo total de los artículos es de $' + fPrecio +
            '\nEl costo de la mensajería es de $' + 130 +
            '\nEl costo total es de $' + fPrecioTotal;
        if(productosComprados != '')
            cad += '\nSe enviarán los siguientes productos:' + productosComprados;
        if(productosApartados != '')
            cad += '\nSe apartarán los siguientes productos:' + productosApartados;
        cad += '\n\n¿Desea continuar?';
        return confirm(cad);
    }
    alert('Sólo puede apartar programas que aún no salgan o cuya existencia sea cero');
    return false;
}
function registrarUsuario(txtUsuario, txtPsswd) {
    if(txtUsuario == '') {
        alert('El nombre no debe estar vacío');
        return false;
    }
    if(txtPsswd == '') {
        alert('Debe especificar una contraseña');
        return false;
    }
    var salida=document.getElementById('formulario');
    salida.removeChild(document.getElementById('tablaRegistro'));
    var tabla=document.createElement('table');
    var tr;
    var td;
    tr=document.createElement('tr');
    td=document.createElement('td');
    td.appendChild(document.createTextNode('Bienvenido ' + txtUsuario));
    tr.appendChild(td);
    tabla.appendChild(tr);
    salida.appendChild(tabla);
    var boton=document.createElement('input');
    boton.value='Enviar';
    boton.type='submit';
    boton.setAttribute('onclick','return validarCantidad();');
    //boton.setAttribute('onClick','validarCantidad()==true?submit():alert()');
    boton.setAttribute('class', 'submit2');
    document.getElementById('boton').appendChild(boton);
    validarInicio();
    return true;
}