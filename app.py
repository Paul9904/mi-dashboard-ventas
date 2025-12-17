import streamlit as st
import pandas as pd
import plotly.express as px

# Configuración de página
st.set_page_config(page_title="Dashboard Ventas", layout="wide")

# Cargar datos
@st.cache_data
# --- REEMPLAZA ESTA PARTE EN TU APP.PY ---

@st.cache_data(ttl=60) # Se actualiza cada 10 minutos
def load_data():
    # 1. PEGA AQUÍ TU URL DE GOOGLE SHEETS
    gsheet_url = "https://docs.google.com/spreadsheets/d/1rUpHk_1bZwFl300Z27LpblN-CVIgcxbFeyiVQ_zDfpY/edit?usp=sharing"
    
    # 2. TRANSFORMAMOS LA URL PARA DESCARGA DIRECTA EN CSV
    csv_url = gsheet_url.replace('/edit?usp=sharing', '/export?format=csv')
    
    # 3. LEEMOS LOS DATOS (Google Sheets suele exportar con coma "," por defecto)
    df = pd.read_csv(csv_url)
    
    # 4. LIMPIEZA IGUAL QUE ANTES
    df['Fecha de factura'] = pd.to_datetime(df['Fecha de factura'], dayfirst=True)
    df['Vendedor'] = df['Vendedor'].fillna("Sin Vendedor")
    df['Total en moneda'] = pd.to_numeric(df['Total en moneda'], errors='coerce').fillna(0)
    df['% Margen'] = pd.to_numeric(df['% Margen'], errors='coerce').fillna(0)
    
    return df

try:
    df = load_data()

    # --- BARRA LATERAL (Filtros) ---
    st.sidebar.title("Filtros")
    vendedores = st.sidebar.multiselect(
        "Selecciona Vendedores:",
        options=df["Vendedor"].unique(),
        default=df["Vendedor"].unique()
    )

    df_selection = df.query("Vendedor == @vendedores")

    # --- PÁGINA PRINCIPAL ---
    st.title("📊 Reporte Interactivo de Ventas")
    
    # KPIs Principales
    total_ventas = df_selection["Total en moneda"].sum()
    margen_medio = df_selection["% Margen"].mean()
    ticket_promedio = df_selection["Total en moneda"].mean() if not df_selection.empty else 0

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Ventas Totales", f"US$ {total_ventas:,.2f}")
    with col2:
        st.metric("Margen Promedio", f"{margen_medio:.2f}%")
    with col3:
        st.metric("Ticket Promedio", f"US$ {ticket_promedio:,.2f}")

    st.markdown("---")

    # GRÁFICOS
    col1, col2 = st.columns(2)

    # Ventas por Producto (Top 10) - Corregido para evitar sumar fechas
    with col1:
        top_productos = df_selection.groupby("Producto")[["Total en moneda"]].sum().sort_values(by="Total en moneda").tail(10)
        fig_product = px.bar(
            top_productos,
            x="Total en moneda",
            y=top_productos.index,
            orientation="h",
            title="<b>Top 10 Productos</b>",
            color_discrete_sequence=["#0083B8"]
        )
        st.plotly_chart(fig_product, use_container_width=True)

    # Ventas por Vendedor
    with col2:
        sales_by_vendedor = df_selection.groupby("Vendedor")[["Total en moneda"]].sum()
        fig_vendedor = px.pie(
            sales_by_vendedor,
            values="Total en moneda",
            names=sales_by_vendedor.index,
            title="<b>Participación Vendedores</b>",
            hole=.3
        )
        st.plotly_chart(fig_vendedor, use_container_width=True)

    # Evolución Temporal
    sales_by_date = df_selection.groupby("Fecha de factura")[["Total en moneda"]].sum().reset_index()
    fig_line = px.line(
        sales_by_date,
        x="Fecha de factura",
        y="Total en moneda",
        title="<b>Evolución de Ventas en el Tiempo</b>",
        template="plotly_white"
    )
    st.plotly_chart(fig_line, use_container_width=True)

except Exception as e:
    st.error(f"Hubo un problema: {e}")