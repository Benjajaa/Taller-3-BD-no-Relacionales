import pandas as pd
from sqlalchemy import create_engine
import time

print("Conectando a TimescaleDB en Docker (Puerto 5435)...")
engine = create_engine('postgresql://admin:secreto@localhost:5435/ventas_olap')

ruta_csv = "../data/compras.csv"
print(f"Leyendo el dataset desde {ruta_csv}...")
df = pd.read_csv(ruta_csv)

print("Transformando los datos al modelo en Estrella...")

# Dimensiones 
dim_ubicacion = df[['ciudad']].drop_duplicates().reset_index(drop=True)
dim_ubicacion['id_ciudad'] = dim_ubicacion.index + 1

dim_producto = df[['producto', 'categoria']].drop_duplicates().reset_index(drop=True)
dim_producto['id_producto'] = dim_producto.index + 1

dim_pago = df[['metodopago']].drop_duplicates().reset_index(drop=True)
dim_pago['id_metodopago'] = dim_pago.index + 1

#  Tabla de Hechos 
print("Cruzando datos para armar la Fact Table...")
df_fact = df.merge(dim_ubicacion, on='ciudad')
df_fact = df_fact.merge(dim_producto, on=['producto', 'categoria'])
df_fact = df_fact.merge(dim_pago, on='metodopago')

fact_ventas = df_fact[['usuarioid', 'edad', 'precio', 'fecha', 'hora', 'id_ciudad', 'id_producto', 'id_metodopago']]

print("Subiendo Tablas de Dimensiones...")
dim_ubicacion.to_sql('dim_ubicacion', engine, if_exists='replace', index=False)
dim_producto.to_sql('dim_producto', engine, if_exists='replace', index=False)
dim_pago.to_sql('dim_pago', engine, if_exists='replace', index=False)

print("Subiendo Tabla de Hechos a Docker. Por favor espera...")
inicio = time.time()
fact_ventas.to_sql('fact_ventas', engine, if_exists='replace', index=False, chunksize=100000)
fin = time.time()

print(f"Proceso ETL completado con éxito en {round((fin - inicio) / 60, 2)} minutos")