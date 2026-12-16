package modelo;

import java.sql.Connection;
import java.sql.PreparedStatement;

/** Comprueba filtros y límites reales contra el PostgreSQL temporal del ejecutor HTTP. */
public final class CatalogoAisladoProbe {
    private static void comprobar(boolean condicion, String mensaje) {
        if (!condicion) throw new AssertionError(mensaje);
    }

    public static void main(String[] args) throws Exception {
        String url = System.getenv("TIENDASW_DB_URL");
        if (!"1".equals(System.getenv("TIENDASW_PRUEBA_DESECHABLE")) || url == null
                || !url.matches("jdbc:postgresql://127\\.0\\.0\\.1:[0-9]+/tiendasw_pruebas")) {
            throw new IllegalStateException("Ejecute esta prueba solo contra la base temporal");
        }
        CatalogoArticulos catalogo = new CatalogoArticulos();
        CatalogoArticulos.Pagina inicial = catalogo.buscar("", "", "", 1, 10);
        comprobar(inicial.getTotal() == 12 && inicial.getArticulos().size() == 10
                && inicial.getTotalPaginas() == 2, "Primera página inicial incorrecta");
        comprobar(catalogo.buscar("", "", "", 2, 10).getArticulos().size() == 2,
                "Última página incompleta incorrecta");
        comprobar(catalogo.buscar("", "", "", 50, 10).getNumero() == 2,
                "No se ajustó una página fuera de rango");
        comprobar(catalogo.buscar("Dado de Baja", "", "", 1, 10).getTotal() == 0,
                "Apareció un artículo dado de baja");
        comprobar(catalogo.buscar("inexistente", "", "", 1, 10).getTotal() == 0,
                "La búsqueda sin resultados devolvió artículos");
        comprobar(catalogo.buscar("Office", "Microsoft", "Ofimática", 1, 10).getTotal() == 1,
                "Fallaron los filtros combinados");
        comprobar(catalogo.buscar("' OR '1'='1", "", "", 1, 10).getTotal() == 0,
                "El filtro alteró la consulta SQL");
        try {
            try (Connection conexion = AccesoDatos.conectar();
                 PreparedStatement insercion = conexion.prepareStatement(
                         "insert into articulo (clave,nombre,marca,fechasalida,tipo,precio,existencia,"
                         + "requisitosHW,requisitosSW,descripcion,imagen,bajalogica) "
                         + "values (?,?,?,DATE '2020-01-01',?,1,1,'HW','SW','Prueba','SW00001',?)")) {
                for (int i = 0; i < 12; i++) {
                    insercion.setString(1, String.format("PG%05d", i));
                    insercion.setString(2, "Igual Paginación");
                    insercion.setString(3, "Casa d'Óscar");
                    insercion.setString(4, "Prueba");
                    insercion.setInt(5, i == 11 ? 1 : 0);
                    insercion.addBatch();
                }
                insercion.setString(1, "PG00012");
                insercion.setString(2, "Especial 100%_!");
                insercion.setString(3, "Casa d'Óscar");
                insercion.setString(4, "Otro");
                insercion.setInt(5, 0);
                insercion.addBatch();
                insercion.executeBatch();
            }
            CatalogoArticulos.Pagina primera = catalogo.buscar("paginación", "d'Óscar", "prueba", 1, 10);
            CatalogoArticulos.Pagina segunda = catalogo.buscar("paginación", "d'Óscar", "prueba", 2, 10);
            comprobar(primera.getTotal() == 11 && primera.getArticulos().size() == 10
                    && segunda.getArticulos().size() == 1, "No se paginaron los 11 productos activos");
            for (int i = 0; i < 10; i++) {
                comprobar(String.format("PG%05d", i).equals(primera.getArticulos().get(i).getClave()),
                        "El desempate por clave no es estable");
            }
            comprobar("PG00010".equals(segunda.getArticulos().get(0).getClave()), "Última página inestable");
            comprobar(catalogo.buscar("100%_!", "", "", 1, 10).getTotal() == 1,
                    "No se trataron como literales los caracteres especiales");
            comprobar(catalogo.buscar("%", "", "", 1, 10).getTotal() == 1,
                    "El signo % se interpretó como comodín");
            try (Connection conexion = AccesoDatos.conectar();
                 PreparedStatement baja = conexion.prepareStatement(
                         "update articulo set bajalogica=1 where clave in ('PG00009','PG00010')")) {
                baja.executeUpdate();
            }
            CatalogoArticulos.Pagina menos = catalogo.buscar("paginación", "", "prueba", 1, 10);
            comprobar(menos.getTotal() == 9 && menos.getArticulos().size() == 9
                    && menos.getTotalPaginas() == 1, "Límite inferior a 10 incorrecto");
            try (Connection conexion = AccesoDatos.conectar();
                 PreparedStatement alta = conexion.prepareStatement(
                         "update articulo set bajalogica=0 where clave='PG00009'")) {
                alta.executeUpdate();
            }
            CatalogoArticulos.Pagina exacta = catalogo.buscar("paginación", "", "prueba", 1, 10);
            comprobar(exacta.getTotal() == 10 && exacta.getArticulos().size() == 10
                    && exacta.getTotalPaginas() == 1, "Límite exacto de 10 incorrecto");
        } finally {
            try (Connection conexion = AccesoDatos.conectar();
                 PreparedStatement borrar = conexion.prepareStatement(
                         "delete from articulo where clave >= 'PG00000' and clave <= 'PG00012'")) {
                borrar.executeUpdate();
            }
        }
        System.out.println("OK: filtros SQL, acentos, literales, baja, límites de página y desempate estable.");
    }
}
