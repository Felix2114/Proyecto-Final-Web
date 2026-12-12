package modelo.filtro;
import java.io.IOException;

import javax.servlet.*;
import javax.servlet.http.*;

import modelo.jbs.Identificado;

public class FiltroAcceso implements Filter {
	FilterConfig config = null;
	ServletContext servletContext = null;

	public void init(FilterConfig filterConfig) throws ServletException{
		config = filterConfig;
		servletContext = config.getServletContext();
	}
	
	public void doFilter(ServletRequest request, ServletResponse response, FilterChain chain)
	throws IOException, ServletException{
		HttpServletRequest httpRequest = (HttpServletRequest)request;
		HttpServletResponse httpResponse = (HttpServletResponse)response;
		HttpSession session = httpRequest.getSession();
		Identificado oFirm;
		/*obtener objeto de sesión*/
		oFirm = (Identificado)session.getAttribute("oIdentificado");
		if (oFirm == null){
			httpResponse.sendRedirect("../index.xhtml");
		}else{
			chain.doFilter(request, response);
		}
	}

	public void destroy() {
	}


}
