import streamlit as st
import requests
import pandas as pd


st.set_page_config(page_title="Dashboard - Taller 3", layout="wide")
st.title(" Dashboard Analítico de Ventas")

API_URL = "http://127.0.0.1:8000/api"

try:
    filtros_data = requests.get(f"{API_URL}/filtros").json()
    ciudades_opciones = ["Todas"] + filtros_data["ciudades"]
    categorias_opciones = ["Todas"] + filtros_data["categorias"]
    fechas_opciones = ["Todas"] + filtros_data["fechas"]
    pagos_opciones = ["Todas"] + filtros_data["pagos"]
except:
    st.error("Error de conexión con la API. Verifica que FastAPI esté corriendo.")
    st.stop()

# 4 Filtros
st.sidebar.header("Filtros Dinámicos")
ciudad_sel = st.sidebar.selectbox("Ciudad", ciudades_opciones)
categoria_sel = st.sidebar.selectbox("Categoría", categorias_opciones)
fecha_sel = st.sidebar.selectbox("Fecha", fechas_opciones)
pago_sel = st.sidebar.selectbox("Método de Pago", pagos_opciones)

params = {"ciudad": ciudad_sel, "categoria": categoria_sel, "fecha": fecha_sel, "pago": pago_sel}
response = requests.get(f"{API_URL}/dashboard", params=params).json()
kpis = response["kpis"]
graficos = response["graficos"]

# El Dashboard Principal
st.markdown("### Dashboard Principal")
col1, col2, col3 = st.columns(3)
col1.metric("Total de Ventas", f"${kpis['total_ventas']:,.0f}")
col2.metric("Promedio de Gasto", f"${kpis['promedio_gasto']:,.0f}")
col3.metric("Categoría más vendida", kpis['top_categoria'])

st.markdown("<br>", unsafe_allow_html=True)

col4, col5, col6 = st.columns(3)
col4.metric("Producto más vendido", kpis['top_producto'])
col5.metric("Ciudad con más compras", kpis['top_ciudad'])
col6.metric("Método de pago más utilizado", kpis['top_pago'])

st.markdown("---")

#Las 6 Visualizaciones
st.markdown("### Visualizaciones")

# Fila 1
g_col1, g_col2 = st.columns(2)
with g_col1:
    st.subheader("Ventas por Categoría")
    df_cat = pd.DataFrame(graficos["categorias"])
    if not df_cat.empty: st.bar_chart(df_cat.set_index("categoria"))

with g_col2:
    st.subheader("Compras por Ciudad")
    df_ciu = pd.DataFrame(graficos["ciudades"])
    if not df_ciu.empty: st.bar_chart(df_ciu.set_index("ciudad"))

st.markdown("---")

# Fila 2
g_col3, g_col4 = st.columns(2)
with g_col3:
    st.subheader("Compras por Rango Etario")
    df_edad = pd.DataFrame(graficos["edades"])
    if not df_edad.empty: st.bar_chart(df_edad.set_index("rango"))

with g_col4:
    st.subheader("Ventas por Fecha")
    df_fec = pd.DataFrame(graficos["fechas"])
    if not df_fec.empty: st.line_chart(df_fec.set_index("fecha"))

st.markdown("---")

# Fila 3
g_col5, g_col6 = st.columns(2)
with g_col5:
    st.subheader("Productos Más Vendidos (Top 10)")
    df_prod = pd.DataFrame(graficos["productos"])
    if not df_prod.empty: st.bar_chart(df_prod.set_index("producto"))

with g_col6:
    st.subheader("Métodos de Pago Más Usados")
    df_pag = pd.DataFrame(graficos["pagos"])
    if not df_pag.empty: st.bar_chart(df_pag.set_index("metodopago"))