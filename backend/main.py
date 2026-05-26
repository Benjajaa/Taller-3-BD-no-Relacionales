from fastapi import FastAPI
from sqlalchemy import create_engine, text
import pandas as pd

app = FastAPI(title="API Analítica - Taller 3")

engine = create_engine('postgresql://admin:secreto@localhost:5435/ventas_olap')

@app.get("/api/filtros")
def obtener_filtros():
    with engine.connect() as conn:
        ciudades = pd.read_sql(text("SELECT ciudad FROM dim_ubicacion"), conn)['ciudad'].tolist()
        categorias = pd.read_sql(text("SELECT DISTINCT categoria FROM dim_producto"), conn)['categoria'].tolist()
        fechas = pd.read_sql(text("SELECT DISTINCT fecha FROM fact_ventas ORDER BY fecha"), conn)['fecha'].tolist()
        pagos = pd.read_sql(text("SELECT metodopago FROM dim_pago"), conn)['metodopago'].tolist()
        return {"ciudades": ciudades, "categorias": categorias, "fechas": fechas, "pagos": pagos}

@app.get("/api/dashboard")
def obtener_datos_dashboard(ciudad: str = "Todas", categoria: str = "Todas", fecha: str = "Todas", pago: str = "Todas"):
    # Construccion de los 4 filtros dinamicos
    filtro_sql = ""
    if ciudad != "Todas":
        filtro_sql += f" AND u.ciudad = '{ciudad}'"
    if categoria != "Todas":
        filtro_sql += f" AND p.categoria = '{categoria}'"
    if fecha != "Todas":
        filtro_sql += f" AND f.fecha = '{fecha}'"
    if pago != "Todas":
        filtro_sql += f" AND m.metodopago = '{pago}'"

    base_joins = f"""
        FROM fact_ventas f
        JOIN dim_ubicacion u ON f.id_ciudad = u.id_ciudad
        JOIN dim_producto p ON f.id_producto = p.id_producto
        JOIN dim_pago m ON f.id_metodopago = m.id_metodopago
        WHERE 1=1 {filtro_sql}
    """

    with engine.connect() as conn:
        kpis = pd.read_sql(text(f"SELECT SUM(f.precio) as total_ventas, AVG(f.precio) as promedio_gasto {base_joins}"), conn)
        top_cat = pd.read_sql(text(f"SELECT p.categoria, SUM(f.precio) as v {base_joins} GROUP BY p.categoria ORDER BY v DESC LIMIT 1"), conn)
        top_prod = pd.read_sql(text(f"SELECT p.producto, SUM(f.precio) as v {base_joins} GROUP BY p.producto ORDER BY v DESC LIMIT 1"), conn)
        top_ciudad = pd.read_sql(text(f"SELECT u.ciudad, COUNT(*) as c {base_joins} GROUP BY u.ciudad ORDER BY c DESC LIMIT 1"), conn)
        top_pago = pd.read_sql(text(f"SELECT m.metodopago, COUNT(*) as c {base_joins} GROUP BY m.metodopago ORDER BY c DESC LIMIT 1"), conn)

        # Las 6 visualizaciones
        v_cat = pd.read_sql(text(f"SELECT p.categoria, SUM(f.precio) as total {base_joins} GROUP BY p.categoria ORDER BY total DESC"), conn)
        v_ciu = pd.read_sql(text(f"SELECT u.ciudad, COUNT(*) as total {base_joins} GROUP BY u.ciudad ORDER BY total DESC"), conn)
        v_fec = pd.read_sql(text(f"SELECT f.fecha, SUM(f.precio) as total {base_joins} GROUP BY f.fecha ORDER BY f.fecha"), conn)
        v_prod = pd.read_sql(text(f"SELECT p.producto, SUM(f.precio) as total {base_joins} GROUP BY p.producto ORDER BY total DESC LIMIT 10"), conn)
        v_pag = pd.read_sql(text(f"SELECT m.metodopago, COUNT(*) as total {base_joins} GROUP BY m.metodopago ORDER BY total DESC"), conn)
        
        query_edades = f"""
            SELECT 
                CASE 
                    WHEN f.edad < 25 THEN '1. Menores de 25'
                    WHEN f.edad BETWEEN 25 AND 39 THEN '2. 25-39 años'
                    WHEN f.edad BETWEEN 40 AND 54 THEN '3. 40-54 años'
                    ELSE '4. 55+ años'
                END as rango, COUNT(*) as total {base_joins} GROUP BY rango ORDER BY rango
        """
        v_edad = pd.read_sql(text(query_edades), conn)

    return {
        "kpis": {
            "total_ventas": float(kpis['total_ventas'][0] or 0),
            "promedio_gasto": float(kpis['promedio_gasto'][0] or 0),
            "top_categoria": top_cat['categoria'][0] if not top_cat.empty else "-",
            "top_producto": top_prod['producto'][0] if not top_prod.empty else "-",
            "top_ciudad": top_ciudad['ciudad'][0] if not top_ciudad.empty else "-",
            "top_pago": top_pago['metodopago'][0] if not top_pago.empty else "-"
        },
        "graficos": {
            "categorias": v_cat.to_dict(orient="records"),
            "ciudades": v_ciu.to_dict(orient="records"),
            "fechas": v_fec.to_dict(orient="records"),
            "productos": v_prod.to_dict(orient="records"),
            "pagos": v_pag.to_dict(orient="records"),
            "edades": v_edad.to_dict(orient="records")
        }
    }