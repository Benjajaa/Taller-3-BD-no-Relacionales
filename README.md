# Taller 3: Sistema Analítico OLAP de Ventas

## Descripción del Proyecto
Este proyecto implementa una arquitectura analítica (OLAP) para el procesamiento y visualización de un dataset de ventas masivo (5 millones de registros). Se utiliza un esquema en estrella (Star Schema) para optimizar las consultas analíticas.

## Arquitectura del Sistema
El sistema se compone de tres capas desacopladas:
- **Capa de Almacenamiento:** Base de datos PostgreSQL/TimescaleDB desplegada mediante Docker.
- **Capa de Transformación (ETL):** Proceso de limpieza, normalización y carga de datos en Python.
- **Capa de Servicio (Backend):** API RESTful desarrollada con FastAPI.
- **Capa de Visualización (Frontend):** Dashboard interactivo desarrollado en Streamlit.



## Estructura del Repositorio
```text
├── backend/            # API FastAPI y lógica de consultas SQL
├── etl/                # Scripts de carga y modelado (ETL)
├── frontend/           # Interfaz de usuario (Streamlit)
├── docker-compose.yml  # Orquestación de contenedores
├── requirements.txt    # Dependencias del proyecto
└── README.md           # Documentación técnica
```

## Requerimientos previos

Docker Desktop (versión 4.0+)

Python 3.11 o superior.

## Configuración y Despliegue
Para inicializar el entorno, ejecute los siguientes comandos en la raíz del proyecto:

Despliegue de infraestructura:

## Preparación de los Datos
Para que el proceso ETL funcione correctamente:
1. Cree una carpeta llamada `data` en la raíz del proyecto.
2. Coloque su archivo de datos `compras_dataset.csv` dentro de la carpeta `data/`.
   *Estructura esperada:*
   ```text
   root/
   ├── data/
   │   └── compras_dataset.csv
   ├── backend/
   ├── etl/
   └── ...

Se sube el docker:
   
```bash
docker-compose up -d
```
Carga de datos:

```Bash
cd etl && python cargar_datos.py
```
Inicio de servicios:

Backend:
```Bash
cd ../backend && uvicorn main:app --reload
```
Frontend:
```Bash
cd ../frontend && streamlit run app.py
```
Especificaciones Técnicas
Modelo: Esquema en estrella (Hechos y Dimensiones).

Filtros Implementados: Ciudad, Categoría, Fecha y Método de Pago.

Visualizaciones: 6 gráficos obligatorios (ventas, compras, evolución temporal, etc.).
