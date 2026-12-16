package modelo;

import java.io.Serializable;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;

/** Consultas del catálogo principal, con filtros literales y paginación en PostgreSQL. */
public final class CatalogoArticulos {
    private static final String FILTROS = " from articulo where bajalogica = 0"
            + " and nombre ilike ? escape '!' and marca ilike ? escape '!'"
            + " and tipo ilike ? escape '!'";

    private static String patron(String texto) {
        String valor = texto == null ? "" : texto.trim();
        return "%" + valor.replace("!", "!!").replace("%", "!%").replace("_", "!_") + "%";
    }

    private static void asignarFiltros(PreparedStatement sentencia, String nombre,
                                        String marca, String categoria) throws SQLException {
        sentencia.setString(1, patron(nombre));
        sentencia.setString(2, patron(marca));
        sentencia.setString(3, patron(categoria));
    }

    /** Cuenta y obtiene la página desde la misma instantánea de lectura. */
    public Pagina buscar(String nombre, String marca, String categoria, int paginaSolicitada, int tamanio)
            throws SQLException {
        if (paginaSolicitada < 1 || tamanio < 1 || tamanio > 100) {
            throw new IllegalArgumentException("Página o tamaño fuera de rango");
        }
        try (Connection conexion = AccesoDatos.conectar()) {
            conexion.setReadOnly(true);
            conexion.setTransactionIsolation(Connection.TRANSACTION_REPEATABLE_READ);
            conexion.setAutoCommit(false);
            long total;
            try (PreparedStatement cuenta = conexion.prepareStatement("select count(*)" + FILTROS)) {
                asignarFiltros(cuenta, nombre, marca, categoria);
                try (ResultSet resultado = cuenta.executeQuery()) {
                    resultado.next();
                    total = resultado.getLong(1);
                }
            }
            long paginas = total == 0 ? 1 : 1 + (total - 1) / tamanio;
            int pagina = (int) Math.min(paginaSolicitada, paginas);
            List<Articulo> articulos = new ArrayList<>();
            String sql = "select " + Articulo.COLUMNAS + FILTROS + " order by nombre, clave limit ? offset ?";
            try (PreparedStatement consulta = conexion.prepareStatement(sql)) {
                asignarFiltros(consulta, nombre, marca, categoria);
                consulta.setInt(4, tamanio);
                consulta.setLong(5, (long) (pagina - 1) * tamanio);
                try (ResultSet resultado = consulta.executeQuery()) {
                    while (resultado.next()) {
                        Articulo articulo = new Articulo();
                        articulo.cargar(resultado);
                        articulos.add(articulo);
                    }
                }
            }
            conexion.commit();
            return new Pagina(articulos, total, pagina, paginas);
        }
    }

    public static final class Pagina implements Serializable {
        private static final long serialVersionUID = 1L;
        private final List<Articulo> articulos;
        private final long total;
        private final int numero;
        private final long totalPaginas;

        private Pagina(List<Articulo> articulos, long total, int numero, long totalPaginas) {
            this.articulos = List.copyOf(articulos);
            this.total = total;
            this.numero = numero;
            this.totalPaginas = totalPaginas;
        }
        public List<Articulo> getArticulos() { return articulos; }
        public long getTotal() { return total; }
        public int getNumero() { return numero; }
        public long getTotalPaginas() { return totalPaginas; }
    }
}
