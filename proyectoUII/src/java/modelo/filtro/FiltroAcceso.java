package modelo.filtro;
import java.io.IOException;

import jakarta.servlet.*;
import jakarta.servlet.http.*;
import jakarta.inject.Inject;

import modelo.jbs.Identificado;

public class FiltroAcceso implements Filter {
	@Inject
	private Identificado identificado;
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
		HttpSession session = httpRequest.getSession(false);
		if (session == null || !identificado.isIdentificado()){
			httpResponse.sendRedirect("../index.xhtml");
		}else{
			chain.doFilter(request, response);
		}
	}

	public void destroy() {
	}


}
