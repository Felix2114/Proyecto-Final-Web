package modelo;

import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Vector;

public class Articulo implements java.io.Serializable {
    private static final long serialVersionUID = 1L;
    private String clave;
    private String nombre;
    private String marca;
    private Date fechaSalida;
    private String tipo;
    private float precio;
    private int existencia;
    private String requisitosHW;
    private String requisitosSW;
    private String descripcion;
    private String imagen;
    private int bajaLogica = 0;
    
    transient AccesoDatos oAD = null;

    public String getClave() { return this.clave; }
    public void setClave(String clave) { this.clave = clave; }
    public String getNombre() { return this.nombre; }
    public void setNombre(String nombre) { this.nombre = nombre; }
    public String getMarca() { return this.marca; }
    public void setMarca(String marca) { this.marca = marca; }
    public Date getFechaSalida() { return this.fechaSalida; }
    public void setFechaSalida(Date fechaSalida) { this.fechaSalida = fechaSalida; }
    public String getTipo() { return this.tipo; }
    public void setTipo(String tipo) { this.tipo = tipo; }
    public float getPrecio() { return this.precio; }
    public void setPrecio(float precio) { this.precio = precio; }
    public int getExistencia() { return this.existencia; }
    public void setExistencia(int existencia) { this.existencia = existencia; }
    public String getRequisitosHW() { return this.requisitosHW; }
    public void setRequisitosHW(String requisitosHW) { this.requisitosHW = requisitosHW; }
    public String getRequisitosSW() { return this.requisitosSW; }
    public void setRequisitosSW(String requisitosSW) { this.requisitosSW = requisitosSW; }
    public String getDescripcion() { return this.descripcion; }
    public void setDescripcion(String descripcion) { this.descripcion = descripcion; }
    public String getImagen() { return this.imagen; }
    public void setImagen(String imagen) { this.imagen = imagen; }
    public int getBajaLogica() { return this.bajaLogica; }
    public void setBajaLogica(int bajaLogica) { this.bajaLogica = bajaLogica; }
    
    public Articulo[] buscarTodos()throws Exception{
        Articulo arrRet[] = null, oArt=null;
        Vector<Object> rst = null;
        Vector<Articulo> vJug = null;
        String sQuery = "";
        int i=0, nTam = 0;
    
        sQuery = "select clave, nombre, marca, fechaSalida, tipo, precio, existencia," +
                " requisitosHW, requisitosSW, descripcion, imagen, bajalogica" +
                " from  articulo where bajalogica=0;";
        
        if (oAD == null) {
            oAD = new AccesoDatos();
            oAD.conectar();
            rst = oAD.ejecutarConsulta(sQuery);
            oAD.desconectar();
            oAD = null;
        } else {
            oAD.conectar();
            rst = oAD.ejecutarConsulta(sQuery);
            oAD.desconectar();
            oAD = null;
        }
        if (rst != null) {
            vJug = new Vector<Articulo>();
            for (i = 0; i < rst.size(); i++) {
                oArt = new Articulo();
                Vector<Object> vRowTemp = (Vector)rst.elementAt(i);
                
                oArt.setClave(((String)vRowTemp.elementAt(0)));
                oArt.setNombre(((String)vRowTemp.elementAt(1)));
                oArt.setMarca(((String)vRowTemp.elementAt(2)));
                oArt.setFechaSalida(((Date)vRowTemp.elementAt(3)));
                oArt.setTipo(((String)vRowTemp.elementAt(4)));
                oArt.setPrecio(((Float)vRowTemp.elementAt(5)).floatValue());
                oArt.setExistencia(((Long)vRowTemp.elementAt(6)).intValue());
                oArt.setRequisitosHW(((String)vRowTemp.elementAt(7)));
                oArt.setRequisitosSW(((String)vRowTemp.elementAt(8)));
                oArt.setDescripcion(((String)vRowTemp.elementAt(9)));
                oArt.setImagen(((String)vRowTemp.elementAt(10)));
                oArt.setBajaLogica(((Integer)vRowTemp.elementAt(11)).intValue());
                vJug.add(oArt);
            }
            nTam = vJug.size();
            arrRet = new Articulo[nTam];
            
            for (i=0; i<nTam; i++){
                arrRet[i] = vJug.elementAt(i);
            }
        }
	
        return arrRet;
    }
    
    public boolean buscar() throws Exception {
        boolean bRet = false;
        Vector<Object> rst = null;
        String sQuery = "";
        
        if (this.clave == null || this.clave.equals("")) {
            throw new Exception("Articulo.buscar: error de programación, falta indicar clave");
	}
	else {
            sQuery = "select clave, nombre, marca, fechaSalida, tipo, precio, existencia, requisitosHW, requisitosSW, descripcion, imagen, bajalogica" +
                    " from  articulo" +
                    " where clave='" + this.clave + "' and bajalogica = 0;";
            
            if (oAD == null) {
                oAD = new AccesoDatos();
                oAD.conectar();
                rst = oAD.ejecutarConsulta(sQuery);
                oAD.desconectar();
                oAD = null;
            } else {
                oAD.conectar();
                rst = oAD.ejecutarConsulta(sQuery);
                oAD.desconectar();
                oAD = null;
            }
            if (rst != null && rst.size() == 1) {
                Vector<Object> vRowTemp = (Vector)rst.elementAt(0);
                clave = ((String)vRowTemp.elementAt(0));
                nombre = ((String)vRowTemp.elementAt(1));
                marca = ((String)vRowTemp.elementAt(2));
                fechaSalida = ((Date)vRowTemp.elementAt(3));
                tipo = ((String)vRowTemp.elementAt(4));
                precio = ((Float)vRowTemp.elementAt(5)).floatValue();
                existencia = ((Long)vRowTemp.elementAt(6)).intValue();
                requisitosHW = ((String)vRowTemp.elementAt(7));
                requisitosSW = ((String)vRowTemp.elementAt(8));
                descripcion = ((String)vRowTemp.elementAt(9));
                imagen = ((String)vRowTemp.elementAt(10));
                bajaLogica = ((Integer)vRowTemp.elementAt(11)).shortValue();
                bRet = true;
            }
	}
        return bRet;
    }
    
    public int insertar() throws Exception{
        int nRet = 0;
        String sQuery = "";
        SimpleDateFormat fmt = new SimpleDateFormat("yyyy-MM-dd");
        
        if(this.imagen == null || this.imagen.equals(""))
            this.imagen = this.clave;

        if (this.clave == null || this.clave.equals("") ||
                this.nombre == null || this.clave.equals("") ||
                this.marca == null || this.marca.equals("") ||
                this.fechaSalida == null || this.fechaSalida.equals("") ||
                this.tipo == null || this.tipo.equals("") ||
                this.precio == 0 ||
                this.requisitosHW == null || this.requisitosHW.equals("") ||
                this.requisitosSW == null || this.requisitosSW.equals("") ||
                this.descripcion == null || this.descripcion.equals("") ||
                this.imagen == null || this.imagen.equals("") ||
                (this.bajaLogica < 0 || this.bajaLogica > 1)) {
            throw new Exception("Articulo.insertar: error de programación, faltan datos");
	} else {
            sQuery = "insert into articulo(clave, nombre, marca, fechasalida, tipo, precio, existencia, requisitosHW, requisitosSW, descripcion, imagen, bajaLogica)"
                    + " values (" +
                    "'" + this.clave + "', '" + this.nombre +
                    "', '" + this.marca + "', '" + fmt.format(this.fechaSalida) +
                    "', '" + this.tipo + "', " + this.precio +
                    ", " + this.existencia + ", '" + this.requisitosHW +
                    "', '" + this.requisitosSW + "', '" + this.descripcion +
                    "', '" + this.imagen + "', " + 0 + ");";

            /*Si oAD es nulo, tiene que crearlo y conectarlo, de otro modo
              supone que ya viene conectado*/
            if (oAD == null){
                oAD = new AccesoDatos();
		oAD.conectar();
		nRet = oAD.ejecutarComando(sQuery);
		oAD.desconectar();
                oAD = null;
            } else {
		oAD = new AccesoDatos();
		oAD.conectar();
		nRet = oAD.ejecutarComando(sQuery);
		oAD.desconectar();
                oAD = null;
            }
	}
        return nRet;
    }
    
    public int modificar() throws Exception{
        int nRet = 0;
        String sQuery = "";
        SimpleDateFormat fmt = new SimpleDateFormat("yyyy-MM-dd");

        if (this.clave == null || this.clave.equals("") ||
                this.nombre == null || this.nombre.equals("") ||
                this.marca == null || this.marca.equals("") ||
                this.fechaSalida == null ||
                this.tipo == null || this.tipo.equals("") ||
                this.precio == 0 ||
                this.existencia == 0 ||
                this.requisitosHW == null || this.requisitosHW.equals("") ||
                this.requisitosSW == null || this.requisitosSW.equals("") ||
                this.descripcion == null || this.descripcion.equals("") ||
                this.imagen == null || this.imagen.equals("") ||
                (this.bajaLogica < 0 && this.bajaLogica > 1)) {
            throw new Exception("Articulo.insertar: error de programación, faltan datos");
        } else {
            System.out.println("A: " + this.fechaSalida);
            java.util.GregorianCalendar gc = new java.util.GregorianCalendar();
            gc.setTime((java.util.Date)this.fechaSalida);
            gc.set(java.util.Calendar.DAY_OF_MONTH, gc.get(java.util.Calendar.DAY_OF_MONTH)+1);
            this.fechaSalida = gc.getTime();
            System.out.println("D: " + this.fechaSalida);
            
            sQuery = "update articulo" +
                    " set nombre = '" + this.nombre + "', marca = '" + this.marca +
                    "', fechasalida = '" + fmt.format(this.fechaSalida) + "', tipo = '" + this.tipo +
                    "', precio = '" + this.precio + "', existencia = '" + this.existencia +
                    "', requisitosHW = '" + this.requisitosHW + "', requisitosSW = '" + this.requisitosSW +
                    "', descripcion = '" + this.descripcion + "', imagen = '" + this.imagen +
                    "', bajaLogica = " + this.bajaLogica + " where clave='"+this.clave + "';";
            
            /*Si oAD es nulo, tiene que crearlo y conectarlo, de otro modo
              supone que ya viene conectado*/
            if (oAD == null){
                oAD = new AccesoDatos();
		oAD.conectar();
		nRet = oAD.ejecutarComando(sQuery);
		oAD.desconectar();
                oAD = null;
            }
            else{
                oAD.conectar();
		nRet = oAD.ejecutarComando(sQuery);
                oAD.desconectar();
            }
	}
        return nRet;
    }
    
    
    /**
     * Elimina un usuario del repositorio
     * Regresa el número de registros afectados (modificados)
     **/
    public int eliminar() throws Exception{
    int nRet = 0;
    String sQuery = "";

        if (this.clave == null || this.clave.equals("")) {
            throw new Exception("Articulo.eliminar: error de programación, faltan datos");
	}
	else {
            sQuery = "update articulo " +
                    "set bajaLogica = 1 where clave='"+this.clave + "';";

            /*Si oAD es nulo, tiene que crearlo y conectarlo, de otro modo
              supone que ya viene conectado*/
            if (oAD == null){
                oAD = new AccesoDatos();
		oAD.conectar();
		nRet = oAD.ejecutarComando(sQuery);
		oAD.desconectar();
                oAD = null;
            }
            else {
                oAD.conectar();
		nRet = oAD.ejecutarComando(sQuery);
                oAD.desconectar();
                oAD = null;
            }
	}
        return nRet;
    }
    
    public boolean isDisponible() {
        return (this.fechaSalida.before(new java.util.GregorianCalendar().getTime()) && this.existencia > 0);
    }
    public boolean isPublicado() {
        return this.fechaSalida.before(new java.util.GregorianCalendar().getTime());
    }
    
    private String msg = "Apartar";
    private String idChck;
    
    public String getMsg() {
        if(isDisponible())
            msg = "Agregar al carrito";
        return msg;
    }
    public String getChk() {
        if(isDisponible())
            idChck = "cbCantidad";
        else
            idChck = "cbApartado";
        return idChck;
    }
}