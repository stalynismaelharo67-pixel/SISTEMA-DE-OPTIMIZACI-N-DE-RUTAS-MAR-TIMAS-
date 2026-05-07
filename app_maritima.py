import streamlit as st
import folium
from streamlit_folium import st_folium
import random

# --- 1. CONFIGURACIÓN E INTERFAZ DE ALTO NIVEL ---
st.set_page_config(page_title="ESMENA - Sistema de Optimización de Rutas Marítimas Global", layout="wide")

st.markdown("""
    <style>
    .stApp { background-color: #05070a; color: #00f2ff; }
    .stMetric { background-color: #0c1017; border-left: 4px solid #00f2ff; border-radius: 5px; padding: 15px; }
    [data-testid="stSidebar"] { background-color: #080a0d; border-right: 1px solid #00f2ff; }
    iframe { border-radius: 15px; border: 1px solid #00f2ff !important; }
    </style>
    """, unsafe_allow_html=True)

# --- 2. BASE DE DATOS DE 20 RUTAS CON NAVEGACIÓN TÉCNICA (TRACKS REALES) ---
# Se han añadido múltiples puntos intermedios para bordear accidentes geográficos.
RUTAS_TECNICAS = {
    "Nacional: GYE -> Manta": [[-2.21, -79.88], [-2.35, -79.92], [-2.70, -79.90], [-3.10, -80.10], [-3.25, -80.50], [-3.30, -80.95], [-2.80, -81.35], [-2.40, -81.45], [-1.80, -81.25], [-1.25, -81.05], [-0.94, -80.72]],
    "Nacional: GYE -> Galápagos": [[-2.21, -79.88], [-2.60, -79.90], [-3.30, -81.10], [-3.15, -81.60], [-2.50, -84.00], [-1.50, -87.00], [-0.75, -90.30]],
    "Nacional: GYE -> Pto. Bolívar": [[-2.21, -79.88], [-2.30, -79.92], [-2.55, -79.88], [-2.85, -79.95], [-3.15, -80.15], [-3.27, -80.00]],
    "Nacional: GYE -> Esmeraldas": [[-2.21, -79.88], [-3.35, -81.35], [-2.45, -81.60], [-1.00, -81.40], [0.50, -81.00], [1.02, -79.67]],
    "Intl: GYE -> Panamá (Balboa)": [[-2.21, -79.88], [-3.30, -81.35], [-2.40, -81.65], [1.00, -81.80], [4.50, -81.50], [7.20, -80.20], [8.94, -79.56]],
    "Intl: GYE -> Callao (Perú)": [[-2.21, -79.88], [-3.30, -81.20], [-4.80, -81.80], [-8.00, -81.00], [-10.50, -79.50], [-12.05, -77.15]],
    "Intl: GYE -> Valparaíso (Chile)": [[-2.21, -79.88], [-3.35, -81.40], [-6.00, -82.00], [-15.00, -78.00], [-25.00, -74.00], [-33.02, -71.62]],
    "Intl: GYE -> Buenaventura (Col)": [[-2.21, -79.88], [-3.30, -81.40], [-2.00, -81.60], [2.00, -80.50], [3.90, -77.07]],
    "Intl: GYE -> Los Ángeles (USA)": [[-2.21, -79.88], [-3.40, -81.65], [10.00, -95.00], [20.00, -110.00], [33.74, -118.24]],
    "Intl: GYE -> Miami (USA)": [[-2.21, -79.88], [8.95, -79.55], [9.50, -79.80], [18.00, -82.00], [24.00, -81.00], [25.76, -80.19]],
    "Intl: GYE -> Nueva York (USA)": [[-2.21, -79.88], [8.95, -79.55], [20.00, -75.00], [35.00, -74.50], [40.71, -74.00]],
    "Intl: GYE -> Santos (Brasil)": [[-2.21, -79.88], [-3.50, -81.30], [-15.00, -80.00], [-40.00, -75.00], [-56.50, -67.50], [-45.00, -45.00], [-23.95, -46.33]],
    "Intl: GYE -> Barcelona (Esp)": [[-2.21, -79.88], [8.95, -79.55], [25.00, -60.00], [35.50, -10.00], [36.10, -5.30], [41.38, 2.17]],
    "Intl: GYE -> Ciudad del Cabo": [[-2.21, -79.88], [-3.50, -81.30], [-56.00, -67.00], [-45.00, 0.00], [-33.92, 18.42]],
    "Transp: GYE -> Shanghái": [[-2.21, -79.88], [-3.40, -81.60], [10.00, -140.00], [25.00, 160.00], [31.22, 121.48]],
    "Transp: GYE -> Yokohama": [[-2.21, -79.88], [-3.40, -81.60], [20.00, -160.00], [35.44, 139.63]],
    "Transp: GYE -> Busan": [[-2.21, -79.88], [-3.40, -81.60], [20.00, -170.00], [35.17, 129.07]],
    "Transp: GYE -> Sídney": [[-2.21, -79.88], [-3.50, -81.30], [-10.00, -140.00], [-33.86, 151.20]],
    "Regional: GYE -> Paita": [[-2.21, -79.88], [-3.00, -80.50], [-4.50, -81.30], [-5.08, -81.11]],
    "Regional: GYE -> Pto. Quetzal": [[-2.21, -79.88], [-3.30, -81.50], [10.00, -92.00], [13.91, -90.79]]
}

# --- 3. PANEL SUPERIOR DINÁMICO (CLIMA Y ESTADO) ---
st.title("🚢 SISTEMA DE OPTIMIZACIÓN DE RUTAS MARÍTIMAS - ESMENA")
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.info("⚓ **CADETES:** GRUPO NUMERO 1")
with c2:
    st.metric("🌡️ TEMP", "24.5°C", "Estable")
with c3:
    st.metric("💨 VIENTO", "15 Knots", "SW")
with c4:
    st.metric("📡 SEÑAL AIS", "ACTIVA", "GNSS-L1")

# --- 4. BARRA LATERAL (DATOS DEL BUQUE) ---
st.sidebar.header("🕹️ CONTROL DE DERROTA")
seleccion = st.sidebar.selectbox("Seleccione Ruta Técnica:", list(RUTAS_TECNICAS.keys()))
st.sidebar.markdown("---")
st.sidebar.subheader("🛳️ MI BUQUE: MT KRAKEN")
st.sidebar.write("**Tipo:** Petrolero / Suezmax")
st.sidebar.write("**Calado:** 142 m")
st.sidebar.write(f"**Destino:** {seleccion.split('->')[1]}")
st.sidebar.warning("⚠️ REVISAR CARTA IOA 1070")

# --- 5. GENERACIÓN DE TRÁFICO AIS ESTABLE ---
@st.cache_data
def generar_trafico_estatico():
    puntos = []
    # Concentraciones en puertos principales
    centros = [(-2.2, -79.9), (-0.9, -80.7), (8.9, -79.5), (-12.0, -77.1), (40.7, -74.0)]
    for lat, lon in centros:
        for _ in range(12):
            puntos.append([lat + random.uniform(-0.15, 0.15), lon + random.uniform(-0.15, 0.15)])
    # Buques en rutas oceánicas
    for _ in range(60):
        puntos.append([random.uniform(-50, 50), random.uniform(-170, 20)])
    return puntos

# --- 6. LÓGICA DEL MAPA Y RENDERIZADO ---
coords = RUTAS_TECNICAS[seleccion]
# Centrado inteligente
avg_lat = sum(p[0] for p in coords) / len(coords)
avg_lon = sum(p[1] for p in coords) / len(coords)

m = folium.Map(location=[avg_lat, avg_lon], zoom_start=4, tiles="CartoDB dark_matter")

# Track de Navegación (Línea Neón con efecto de resplandor)
folium.PolyLine(coords, color="#00f2ff", weight=4, opacity=0.8, tooltip="Track de Navegación").add_to(m)

# Waypoints (Puntos de giro técnicos en el track)
for i, p in enumerate(coords):
    color = "blue" if i == 0 else "red" if i == len(coords)-1 else "yellow"
    folium.CircleMarker(location=p, radius=3, color=color, fill=True).add_to(m)

# Tráfico AIS
for p_ais in generar_trafico_estatico():
    folium.CircleMarker(location=p_ais, radius=2, color="#ff4b4b", fill=True, opacity=0.6).add_to(m)

# Ejecución limpia del mapa para evitar el error de "páginas montadas"
st_folium(m, width=1300, height=650, key=f"ecdis_map_{seleccion}")

st.caption("🚨 Software desarrollado para la Formación de Oficiales de la Marina Mercante del Ecuador.")