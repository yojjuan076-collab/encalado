import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# 1. Configuración de la plataforma
st.set_page_config(
    page_title="Dashboard de Encalado", 
    page_icon="🌱", 
    layout="wide"
)

st.title("🌱 Dashboard Interactivo: Optimización de Encalado")
st.markdown("Transformación del modelo matemático para la gestión de enmiendas en suelos agrícolas.")
st.divider()

# 2. Barra lateral para parámetros globales
st.sidebar.header("⚙️ Parámetros Globales")
peso_ha = st.sidebar.number_input(
    "Peso de la capa arable (kg/ha):", 
    min_value=500000, 
    max_value=4000000, 
    value=2000000, 
    step=100000,
    help="Por defecto, 2,000,000 kg/ha equivale a una profundidad de 20 cm con una densidad aparente de 1.0 g/cm³."
)

# 3. Organización de la interfaz en Pestañas (Tabs)
tab1, tab2 = st.tabs(["📊 Cálculo Individual y Simulación", "📈 Análisis Multicriterio (PRNT)"])

# --- PESTAÑA 1: CÁLCULO INDIVIDUAL ---
with tab1:
    col_in, col_out = st.columns([1, 2])
    
    with col_in:
        st.subheader("📥 Datos de Entrada")
        acidez = st.number_input(
            "Acidez de cambio (cmol_c/dm³):", 
            min_value=0.0, 
            max_value=15.0, 
            value=1.5, 
            step=0.1
        )
        prnt = st.slider(
            "PRNT de la enmienda comercial (%):", 
            min_value=10, 
            max_value=100, 
            value=85, 
            step=5
        )
        
        # Lógica matemática original recalculada en tiempo real
        kg_cal = (acidez * 100 * peso_ha) / 200000
        kg_ajustado = (kg_cal * 100) / prnt
        ton_ajustado = kg_ajustado / 1000

    with col_out:
        st.subheader("🎯 Recomendación Específica")
        
        # Visualización tipo KPI de impacto rápido
        kpi1, kpi2 = st.columns(2)
        kpi1.metric(label="Requerimiento Neto", value=f"{kg_ajustado:.2f} kg/ha")
        kpi2.metric(label="Equivalente Comercial", value=f"{ton_ajustado:.2f} t/ha")
        
        # Contexto agronómico dinámico según el resultado
        if ton_ajustado > 0:
            st.info(
                f"💡 **Nota de campo:** Para incorporar **{ton_ajustado:.2f} t/ha**, asegúrese de realizar la "
                "aplicación de manera uniforme y con una anticipación mínima de 30 a 45 días antes "
                "de la siembra o de la fertilización nitrogenada/fosfatada."
            )
            if ton_ajustado > 4.0:
                st.warning(
                    "⚠️ **Alerta técnica:** La dosis supera las 4 t/ha. Se recomienda fraccionar la "
                    "aplicación en dos etapas (mitad antes de la arada primaria y mitad antes del rastreo) "
                    "para evitar desequilibrios biológicos o bloqueos de micronutrientes."
                )

# --- PESTAÑA 2: ANÁLISIS MULTICRITERIO ---
with tab2:
    st.subheader("📉 Sensibilidad del Requerimiento según la Calidad del PRNT")
    st.markdown(
        "Este gráfico analiza cómo varía la dosis total requerida en función de la calidad (PRNT) "
        "de la cal disponible en el mercado para tu nivel de acidez actual."
    )
    
    # Generar matriz de datos para simulación de curvas
    rango_prnt = np.arange(40, 105, 5)
    dosis_simuladas = [(kg_cal * 100) / p for p in rango_prnt]
    
    df_simulacion = pd.DataFrame({
        'PRNT (%)': rango_prnt,
        'Dosis Comercial (kg/ha)': dosis_simuladas
    })
    
    # Construcción del gráfico interactivo con Plotly
    fig = px.line(
        df_simulacion, 
        x='PRNT (%)', 
        y='Dosis Comercial (kg/ha)',
        markers=True,
        title=f"Curva de Encalado para Acidez de {acidez} cmol_c/dm³",
        labels={'Dosis Comercial (kg/ha)': 'Dosis Requerida (kg/ha)'}
    )
    fig.update_traces(line_color='#2d6a2d', marker=dict(size=8))
    fig.update_layout(hovermode="x unified")
    
    st.plotly_chart(fig, use_container_width=True)

# 4. Documentación de las fórmulas embebidas en el footer
st.markdown("---")
with st.expander("🔬 Ver Fundamento Matemático del Modelo"):
    st.markdown("Las ecuaciones programadas corresponden al método de neutralización de acidez intercambiable:")
    st.latex(r"Dosis_{base}\ (kg/ha) = \frac{Acidez \times 100 \times Peso_{parcela}}{200,000}")
    st.latex(r"Dosis_{Ajustada}\ (kg/ha) = \frac{Dosis_{base} \times 100}{PRNT}")