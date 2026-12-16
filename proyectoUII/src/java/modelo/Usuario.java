package modelo;

import java.util.Vector;

public class Usuario implements java.io.Serializable {
    private static final long serialVersionUID = 1L;
    protected String clave;
    protected String psswd;
    
    transient AccesoDatos oAD = null;
    
    public void setClave(String clave) { this.clave = clave; }
    public String getClave() { return this.clave; }
    public void setPsswd(String psswd) { this.psswd = psswd; }
    public String getPsswd() { return this.psswd; }
    
    public boolean buscarCvePwd()throws Exception {
        boolean bRet = false;
        Vector<Object> rst = null;
        String sQuery = "";
        
        if (this.clave == null || this.clave.equals("") ||
            this.psswd == null || this.psswd.equals("")) {
            throw new Exception("Usuario.buscar: error de programación, falta indicar clave o contraseña");
	}
	else {
            sQuery = "select clave, psswd" +
                    " from  usuario" +
                    " where clave = '" + this.clave +
                    "' and psswd = '" + psswd +
                    "' and tipo=0";
            
            /*Si oAD es nulo, tiene que crearlo y conectarlo, de otro modo
              supone que ya viene conectado*/
            if (oAD == null){
                oAD = new AccesoDatos();
		oAD.conectar();
		rst = oAD.ejecutarConsulta(sQuery);
		oAD.desconectar();
                oAD = null;
            }
            else{
		rst = oAD.ejecutarConsulta(sQuery);
            }
            if (rst != null && rst.size() == 1) {
                Vector<Object> vRowTemp = (Vector)rst.elementAt(0);
		this.clave = (String) vRowTemp.elementAt(0);
                this.psswd = (String) vRowTemp.elementAt(1);
                bRet = true;
            }
	}
        return bRet;
    }
    
    public int insertar() throws Exception {
        int nRet = 0;
        String sQuery = "";
        
        if (this.clave == null || this.clave.equals("") ||
            this.psswd == null || this.psswd.equals("")) {
            throw new Exception("Usuario.insertar: error de programación, faltan datos");
	}
	else {
            sQuery = "insert into usuario (clave, psswd, tipo)" +
                    " values ('" + this.clave + "', '" + this.psswd + "', 0);";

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
		nRet = oAD.ejecutarComando(sQuery);
            }
	}
        return nRet;
    }
}