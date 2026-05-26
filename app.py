import streamlit as st
import pandas as pd
import numpy as np
import urllib
from sqlalchemy import create_engine
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LinearRegression
import plotly.express as px

# =========================
# 🔗 SQL SERVER
# =========================
params = urllib.parse.quote_plus(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER="mi_servidor";"
    "DATABASE=BI_BD;"
    "UID="mi usuario";"
    "PWD="mi_password""
)

engine = create_engine("mssql+pyodbc:///?odbc_connect=" + params)

# =========================
# 📦 ESTADO GLOBAL
# =========================
if "df" not in st.session_state:
    st.session_state.df = None

if "etl_done" not in st.session_state:
    st.session_state.etl_done = False

if "dataset_name" not in st.session_state:
    st.session_state.dataset_name = ""
    
if "dataset_actual" not in st.session_state:
    st.session_state.dataset_actual = None

# =========================
# ⚙️ CONFIG
# =========================
st.set_page_config(
    page_title="BI Bienestar",
    page_icon="📊",
    layout="wide"
)

# =========================
# 🎨 DISEÑO 
# =========================
st.markdown("""
<style>

.stApp {
    background-color: #F7F8FC;
}

/* SIDEBAR */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#071B4A 0%,#081233 100%);
}
/* TEXTO SIDEBAR */
section[data-testid="stSidebar"] * {
    color: white;
}

/* TITULO */
.titulo {
    font-size: 80px;
    font-weight: 800;
    line-height: 1;
    background: linear-gradient(90deg,#7C3AED,#2563EB);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
/* SUBTITULO */
.subtitulo {
    font-size: 27px;
    color: #1E293B;
    margin-top: 20px;
    line-height: 1.7;
}            
/* RADIO BUTTON */
div[role="radiogroup"] > label {
    background-color: transparent;
    padding: 14px;
    border-radius: 15px;
    margin-bottom: 10px;
    font-size: 22px;
    font-weight: 500;
}

div[role="radiogroup"] > label:hover {
    background: linear-gradient(
        90deg,
        #7C3AED,
        #2563EB
    );
}
/* CARDS */
.card {
    background: white;
    padding: 18px;
    border-radius: 18px;
    box-shadow: 0px 4px 15px rgba(0,0,0,0.08);
}

</style>
""", unsafe_allow_html=True)

# =========================
# 📌 SIDEBAR
# =========================
st.sidebar.markdown("""
<h1 style='
text-align:center;
color:#21D4C5;
font-size:35px;
margin-top:-10px;
'>
BI Bienestar
</h1>
""", unsafe_allow_html=True)

st.sidebar.markdown("""
<h2 style='
text-align:center;
color:#21D4C5;
margin-top:-25px;
font-size:35px;
'>
Estudiantil
</h2>
""", unsafe_allow_html=True)

st.sidebar.write("")
st.sidebar.write("")
menu = st.sidebar.radio( 
    "MENÚ",
    ["🏠 Inicio","📂 Carga Inteligente","⚙️ ETL","❄️ Snowflake Schema","🧠 IA Predictiva","📊 KPIs","📈 Power BI"]
)
st.sidebar.markdown("""
<div style='text-align:center;'>


</div>
""", unsafe_allow_html=True)


# =========================
# 🏠 INICIO (TU DISEÑO ORIGINAL)
# =========================
if menu == "🏠 Inicio":

    col1, col2 = st.columns([1.3,1])

    with col1:
        st.markdown("""
        <div class='titulo'>
        Plataforma BI Integrada -<br>
        Bienestar Físico<br>
        y Mental<br>
        Estudiantil
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class='subtitulo'>
        Plataforma Integral de Analítica Universitaria
        con <b style='color:#2563EB;'>BI</b>,
        <b style='color:#7C3AED;'>Big Data</b> e
        <b style='color:#14B8A6;'>IA Ética</b>
        para la mejora del Bienestar Físico y Mental Estudiantil
        </div>
        """, unsafe_allow_html=True)


    with col2:
        st.image("principal1.png", width=900)

# =========================
# 📂 CARGA
# =========================
elif menu == "📂 Carga Inteligente":

    st.title("📂 Carga Inteligente de Datos")
    if "archivos" not in st.session_state:
        st.session_state.archivos = {}


    archivos = st.file_uploader(
        "Subir Excel o CSV",
        type=["xlsx", "xls", "csv"],
        accept_multiple_files=True

    )

    if archivos:
        for archivo in archivos:
            #CSV
            if archivo.name.endswith(".csv"):
                df = pd.read_csv(archivo)
            #EXCEL
            else:
                df = pd.read_excel(
                archivo,
                engine="openpyxl"
            )
            nombre = archivo.name.replace(".xlsx","")
            #GUARDAR MUCHOS
            st.session_state.archivos[nombre] = df
        
        st.success("✅ Archivos cargados correctamente")
        #MOSTRAR TODOS
        for nombre, df in st.session_state.archivos.items():
            st.subheader(f"📄 {nombre}")
            
            c1, c2, c3 = st.columns(3)
            
            c1.metric(
            "Registros",
            len(df)
            )
            
            c2.metric(
            "Columnas",
            len(df.columns)
            )
            
            c3.metric(
            "Nulos",
            df.isnull().sum().sum()
            )
        st.dataframe(df.head())

        dataset = st.selectbox(
            "📌 Dataset principal",
            list(st.session_state.archivos.keys())
            )
        st.session_state.dataset_actual = dataset
        st.session_state.df = st.session_state.archivos[dataset]

# =========================
# ⚙️ ETL
# =========================
elif menu == "⚙️ ETL":

    st.markdown("""
    <h1 style='
    color:#2563EB;
    font-size:55px;
    font-weight:800;
    '>
    ⚙️ ETL Inteligente
    </h1>
    """, unsafe_allow_html=True)

    # VALIDAR
    if len(st.session_state.archivos) == 0:

        st.warning("⚠️ Primero carga archivos Excel")

        st.stop()

    st.write("")

    # MOSTRAR ARCHIVOS
    st.subheader("📂 Archivos Detectados")

    for nombre, df in st.session_state.archivos.items():

        st.markdown(f"""
        <div class='card'>
        <h3>📄 {nombre}</h3>
        <p>Registros: {len(df)}</p>
        <p>Columnas: {len(df.columns)}</p>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    # BOTÓN ETL
    ejecutar = st.button(
        "🚀 Ejecutar ETL Completo",
        use_container_width=True
    )

    if ejecutar:

        barra = st.progress(0)

        total = len(st.session_state.archivos)

        contador = 0

        # RECORRER TODOS
        for nombre, df in st.session_state.archivos.items():

            # =========================
            # 📥 EXTRACCIÓN
            # =========================

            st.info(f"📥 Extrayendo: {nombre}")

            # =========================
            # ⚙️ TRANSFORMACIÓN
            # =========================

            df.columns = df.columns.str.strip()

            df = df.drop_duplicates(keep="first")

            df = df.fillna("Sin dato")

            # ELIMINAR FILAS VACÍAS
            df = df.dropna(how="all")

            # GUARDAR LIMPIO
            st.session_state.archivos[nombre] = df

            st.success(f"⚙️ Transformación completada: {nombre}")

            # =========================
            # 🗄️ CARGA SQL
            # =========================

            import re
            
            base = re.sub(r'[^a-zA-Z0-9_]', '_', nombre.split(".")[0]).lower()
            if "nota" in base or "rend" in base or "asist" in base:
                tabla = "fact_" + base
            else:
                tabla = "dim_" + base
                
            try:
                df.to_sql(
                    tabla,
                    engine,
                    if_exists="replace",
                    index=False
                )

                st.success(f"🗄️ Tabla cargada: {tabla}")

            except Exception as e:
                st.error(f"❌ Error SQL: {e}")

            contador += 1

            progreso = contador / total

            barra.progress(progreso)

        st.success("🏆 ETL COMPLETO EJECUTADO")

        st.balloons()

        st.session_state.etl_done = True

    if st.button("🗑️ Vaciar Tablas SQL"):
        
        for nombre in st.session_state.archivos.keys():
            tabla = re.sub(r'[^a-zA-Z0-9_]', '_', nombre.split(".")[0]).lower()
            
            try:
                engine.execute(f"DROP TABLE {tabla}")
                st.success(f"Tabla eliminada: {tabla}")
            
            except Exception as e:
                st.error(f"Error eliminando {tabla}: {e}")

# =========================
# ❄️ COPO DE NIEVE (VISUAL SIMPLE PRO)
# =========================
# ==========================================
# ❄️ SNOWFLAKE SCHEMA (VERSIÓN COMPACTA OPTIMIZADA)
# ==========================================
elif menu == "❄️ Snowflake Schema":

    from graphviz import Digraph
    import numpy as np
    import pandas as pd

    df = st.session_state.df

    if df is None:
        st.warning("⚠️ No hay datos")
        st.stop()

    st.title("❄️ Snowflake Schema Empresarial")

    st.markdown("""
    ### Modelo Dimensional BI
    Arquitectura inteligente generada automáticamente según el dataset seleccionado.
    """)

    # =========================
    # COLUMNAS
    # =========================
    columnas_numericas = df.select_dtypes(
        include=np.number
    ).columns.tolist()

    columnas_texto = df.select_dtypes(
        include=["object", "string"]
    ).columns.tolist()

    # ==========================================
    # CONFIGURACIÓN DEL GRAFO (CAMBIO REQUERIDO)
    # ==========================================
    dot = Digraph()

    dot.attr(
        bgcolor="#F8FAFC",
        rankdir="TB",
        splines="polyline",
        size="4.0,4.0!",   # <--- ¡NUEVO! Fuerza a que todo el diagrama mida máximo 4 pulgadas
        ratio="fill",      # <--- ¡NUEVO! Ajusta el contenido al tamaño de arriba
        nodesep="0.2",     # Reduce el espacio horizontal entre nodos
        ranksep="0.3"      # Reduce el espacio vertical entre niveles
    )

    # =========================
    # FACT TABLE CENTRAL
    # =========================
    fact_campos = "\\n".join(
        [f"• {c}" for c in columnas_numericas[:8]]
    )
    
    ds_name = st.session_state.get('dataset_actual', 'DATASET')
    fact_name = (
        ds_name
        .replace(".csv","")
        .replace(".xlsx","")
        .replace(".xls","")
        .upper()
    )

    dot.node(
        "FACT",
        f"FACT_{fact_name}\\n\\n{fact_campos}",
        shape="box",
        style="filled,rounded",
        fillcolor="#14B8A6",
        color="#0F766E",
        fontcolor="white",
        fontsize="11",     
        margin="0.15,0.1"  
    )

    # =========================
    # DIMENSIONES
    # =========================
    for i, col in enumerate(columnas_texto):

        valores_unicos = (
            df[col]
            .dropna()
            .drop_duplicates()
            .astype(str)
            .tolist()
        )
        
        if len(valores_unicos) <= 5:
            texto = "\\n".join(
                [f"• {v}" for v in valores_unicos[:4]] 
            )
        else:
            texto = ""
        
        nombre_dim = f"DIM_{col.upper()}"
        
        dot.node(
            nombre_dim,
            f"{nombre_dim}\\n\\n{texto}" if texto else nombre_dim,
            shape="box",
            style="filled,rounded",
            fillcolor="#7C3AED",
            color="#5B21B6",
            fontcolor="white",
            fontsize="9",     
            margin="0.12,0.08" 
        )
        
        dot.edge(
            nombre_dim,
            "FACT",
            color="#94A3B8",
            arrowsize="0.6"    
        )

    # ==========================================
    # MOSTRAR EN PANTALLA (CAMBIO REQUERIDO)
    # ==========================================
    # Cambiamos use_container_width a False para que respete el tamaño mini asignado arriba
    st.graphviz_chart(dot, use_container_width=False)

    st.success(
        "✅ Snowflake Schema generado correctamente"
    )
# =========================
# 🧠 MACHINE LEARNING
# =========================
elif menu == "🧠 IA Predictiva":

    from sklearn.model_selection import train_test_split
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.metrics import r2_score

    df = st.session_state.df

    if df is None:
        st.warning("⚠️ No hay datos")
        st.stop()

    st.title("🧠 IA Predictiva Empresarial")

    st.markdown("""
    ### Machine Learning Inteligente
    
    El sistema:
    
    ✅ limpia datos  
    ✅ codifica texto  
    ✅ entrena IA  
    ✅ predice automáticamente  
    ✅ calcula precisión
    """)

    # =========================
    # COPIA
    # =========================
    df_ml = df.copy()

    # =========================
    # CODIFICAR TEXTO
    # =========================
    for c in df_ml.select_dtypes(include="object"):

        df_ml[c] = LabelEncoder().fit_transform(
            df_ml[c].astype(str)
        )

    # =========================
    # SELECCIONAR OBJETIVO
    # =========================
    # =========================
    columnas_ia = [
         "riesgo_emocional",
         "bienestar_general",
         "nivel_estres",
         "nivel_ansiedad",
         "promedio_general"
    ]

    encontradas = [
        c for c in columnas_ia
        if c in df_ml.columns
    ]
    if len(encontradas) == 0:
        st.error("""
        ❌ Este dataset no es adecuado para IA Predictiva.
    
        Usa datasets como:
        
        ✅ bienestar.xlsx
        ✅ riesgo.xlsx
        ✅ rendimiento.xlsx
        """)
        st.stop()
    
    # =========================
    # DETECTAR OBJETIVO IA
    # =========================
    
    objetivo = encontradas[0]
    st.success(
        f"🎯 Variable objetivo detectada: {objetivo}"
        )

    # =========================
    # VARIABLES
    # =========================
    X = df_ml.drop(columns=[objetivo])

    y = df_ml[objetivo]

    # =========================
    # DIVIDIR
    # =========================
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42
    )

    # =========================
    # ENTRENAR
    # =========================
    if st.button("🚀 Entrenar IA"):

        barra = st.progress(0)

        for i in range(100):

            barra.progress(i + 1)

        modelo = RandomForestRegressor()

        modelo.fit(X_train, y_train)

        pred = modelo.predict(X_test)

        precision = r2_score(y_test, pred)

        st.success("✅ IA entrenada correctamente")
        # =========================
        # CLASIFICACIÓN RIESGO
        # =========================
        # =========================
        # 🚨 NUEVA CLASIFICACIÓN Y DISEÑO DE RESULTADOS
        # =========================
        
        # 1. TARJETAS DE MÉTRICAS PRINCIPALES
        st.markdown("### 📊 Rendimiento y Evaluación de la IA")
        c1, c2, c3 = st.columns(3)
        
        # Filtrar IDs de la tabla de importancia para que no arruinen la visualización
        importancia = pd.DataFrame({
            "Variable": X.columns,
            "Importancia": modelo.feature_importances_
        }).sort_values(by="Importancia", ascending=False)
        
        importancia_filtrada = importancia[~importancia['Variable'].str.contains('id_', case=False)]
        top_var = importancia_filtrada.iloc[0]['Variable'].replace('_', ' ').title() if not importancia_filtrada.empty else "N/A"

        with c1:
            st.markdown(f"""
            <div class='card' style='text-align: center; border-left: 6px solid #7C3AED;'>
                <p style='color: #64748B; margin:0; font-size:14px; font-weight:600;'>FACTOR CLAVE DETECTADO</p>
                <h2 style='color: #7C3AED; margin:10px 0 0 0; font-size:22px;'>🔍 {top_var}</h2>
            </div>
            """, unsafe_allow_html=True)

        with c2:
            st.markdown(f"""
            <div class='card' style='text-align: center; border-left: 6px solid #2563EB;'>
                <p style='color: #64748B; margin:0; font-size:14px; font-weight:600;'>PRECISIÓN DEL MODELO (R²)</p>
                <h2 style='color: #2563EB; margin:10px 0 0 0; font-size:26px;'>{(precision * 100):.1f}%</h2>
            </div>
            """, unsafe_allow_html=True)

        with c3:
            if precision >= 0.80:
                color_semaforo, texto_semaforo = "#10B981", "🟢 Excelente"
            elif precision >= 0.50:
                color_semaforo, texto_semaforo = "#F59E0B", "🟡 Aceptable"
            else:
                color_semaforo, texto_semaforo = "#EF4444", "🔴 Deficiente"
                
            st.markdown(f"""
            <div class='card' style='text-align: center; border-left: 6px solid {color_semaforo};'>
                <p style='color: #64748B; margin:0; font-size:14px; font-weight:600;'>ESTADO DE CONFIANZA</p>
                <h2 style='color: {color_semaforo}; margin:10px 0 0 0; font-size:22px;'>{texto_semaforo}</h2>
            </div>
            """, unsafe_allow_html=True)

        st.write("")

        # 2. GRÁFICOS INTERACTIVOS ESTILIZADOS
        col_graf1, col_graf2 = st.columns([1.2, 1])

        with col_graf1:
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            grafico_linea = pd.DataFrame({"Real": y_test.values, "Predicción": pred}).head(50)
            fig = px.line(
                grafico_linea, 
                title="📈 Línea de Tendencia: Real vs Predicción IA (Top 50)",
                color_discrete_sequence=["#2563EB", "#14B8A6"]
            )
            fig.update_layout(
                plot_bgcolor="rgba(0,0,0,0)", 
                paper_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=20, r=20, t=40, b=20)
            )
            st.plotly_chart(fig, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with col_graf2:
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            # Mostramos el Top 5 sin incluir las molestas columnas "id_"
            importancia_grafico = importancia_filtrada.head(5)
            
            fig2 = px.bar(
                importancia_grafico,
                x="Importancia",
                y="Variable",
                orientation="h",
                title="🎯 Top Factores de Impacto en el Bienestar",
                color="Importancia",
                color_continuous_scale=["#7C3AED", "#2563EB"]
            )
            fig2.update_layout(
                plot_bgcolor="rgba(0,0,0,0)", 
                paper_bgcolor="rgba(0,0,0,0)",
                showlegend=False, coloraxis_showscale=False,
                margin=dict(l=20, r=20, t=40, b=20)
            )
            fig2.update_yaxes(autorange="reversed") # Pone la barra más importante arriba
            st.plotly_chart(fig2, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        st.write("")

        # 3. TABLA DE RIESGOS Y RECOMENDACIONES ÉTICAS
        st.markdown("### 🚨 Diagnóstico de Riesgos y Recomendaciones")
        
        media_y = y.mean()
        riesgo_total = ["🔴 Alto" if p >= media_y * 1.2 else "🟡 Medio" if p >= media_y * 0.8 else "🟢 Bajo" for p in pred]
        
        col_tabla, col_reco = st.columns([1, 1.2])

        with col_tabla:
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            st.markdown("<p style='font-weight:700; margin-top:0;'>📋 Alumnos Evaluados (Muestra de Pruebas)</p>", unsafe_allow_html=True)
            tabla_riesgo = pd.DataFrame({
                "Valor Real": y_test.values[:10],
                "Predicción IA": pred[:10],
                "Nivel Riesgo": riesgo_total[:10]
            })
            st.dataframe(tabla_riesgo, use_container_width=True, height=215)
            st.markdown("</div>", unsafe_allow_html=True)

        with col_reco:
            st.markdown("<div class='card' style='height: 265px;'>", unsafe_allow_html=True)
            st.markdown("<h4 style='color:#7C3AED; margin-top:0;'>🤖 Recomendaciones de IA ÉTICA</h4>", unsafe_allow_html=True)
            
            if precision >= 0.70:
                st.markdown(f"""
                <div style='background-color: #EFF6FF; padding: 14px; border-radius: 10px; border-left: 4px solid #2563EB; line-height:1.5;'>
                    <b style='color:#1E40AF;'>Análisis Probabilístico Confiable:</b><br>
                    El modelo detecta que <b>{top_var.lower()}</b> es el factor clave. 
                    Se recomienda priorizar citas preventivas automatizadas con el área de soporte a estudiantes clasificados en riesgo <b>🔴 Alto</b>.
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown("""
                <div style='background-color: #FFFBEB; padding: 14px; border-radius: 10px; border-left: 4px solid #D97706; line-height:1.5;'>
                    <b style='color:#92400E;'>Alerta de Variabilidad de Datos:</b><br>
                    La precisión es moderada. Por ética analítica, no use estos resultados para tomar acciones definitivas. 
                    Se sugiere recolectar más muestras antes de realizar intervenciones directas.
                </div>
                """, unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

# =========================
# 📊 KPis
# =========================
elif menu == "📊 KPIs":

    df = st.session_state.df

    if df is None:
        st.warning("⚠️ No hay datos")
        st.stop()

    st.title("📊 KPIs Empresariales")

    st.markdown("""
    ### Indicadores Inteligentes BI
    
    Dashboard ejecutivo generado automáticamente.
    """)
    # =========================
    # CALCULOS CORREGIDOS Y LIMPIOS
    # =========================
    total_registros = len(df)
    total_columnas = len(df.columns)
    total_nulos = df.isnull().sum().sum()
    
    columnas_numericas = len(df.select_dtypes(include=np.number).columns)
    columnas_texto = len(df.select_dtypes(include="object").columns)
    
    calidad = round((1 - (total_nulos / (df.shape[0] * df.shape[1]))) * 100, 1)

    # 1. BLOQUE DE MÉTRICAS BI DE LA DATA
    st.markdown("### 📊 Indicadores Inteligentes BI")
    c1, c2, c3, c4, c5 = st.columns(5)
    
    with c1:
        st.markdown(f"<div class='card' style='text-align:center;'><p style='color:#64748B;font-size:12px;margin:0;font-weight:600;'>REGISTROS</p><h3 style='margin:5px 0 0 0;color:#1E293B;'>{total_registros}</h3></div>", unsafe_allow_html=True)
    with c2:
        st.markdown(f"<div class='card' style='text-align:center;'><p style='color:#64748B;font-size:12px;margin:0;font-weight:600;'>COLUMNAS</p><h3 style='margin:5px 0 0 0;color:#1E293B;'>{total_columnas}</h3></div>", unsafe_allow_html=True)
    with c3:
        st.markdown(f"<div class='card' style='text-align:center;'><p style='color:#64748B;font-size:12px;margin:0;font-weight:600;'>CALIDAD DATA</p><h3 style='margin:5px 0 0 0;color:#10B981;'>{calidad}%</h3></div>", unsafe_allow_html=True)
    with c4:
        st.markdown(f"<div class='card' style='text-align:center;'><p style='color:#64748B;font-size:12px;margin:0;font-weight:600;'>VAR. NUMÉRICAS</p><h3 style='margin:5px 0 0 0;color:#2563EB;'>{columnas_numericas}</h3></div>", unsafe_allow_html=True)
    with c5:
        st.markdown(f"<div class='card' style='text-align:center;'><p style='color:#64748B;font-size:12px;margin:0;font-weight:600;'>VAR. TEXTO</p><h3 style='margin:5px 0 0 0;color:#7C3AED;'>{columnas_texto}</h3></div>", unsafe_allow_html=True)

    st.write("")

    # =========================
    # KPI BIENESTAR (CÁLCULO REAL SIN IDS)
    # =========================
    # Filtramos la data numérica quitando las columnas de ID para no sesgar promedios
    df_numerico_real = df.select_dtypes(include=np.number).drop(
        columns=[c for c in df.columns if any(p in c.lower() for p in ["id", "codigo", "dni"])], 
        errors='ignore'
    )

    # Identificamos si existe una columna directa de bienestar_general o calculamos una aproximación real
    if "bienestar_general" in df.columns:
        promedio_general = round(df["bienestar_general"].mean(), 1)
    elif not df_numerico_real.empty:
        # Si los datos están escalados en base 10 (como estres/ansiedad del 1 al 10), normalizamos a base 100
        if df_numerico_real.max().max() <= 10:
            promedio_general = round(df_numerico_real.mean().mean() * 10, 1)
        else:
            promedio_general = round(df_numerico_real.mean().mean(), 1)
    else:
        promedio_general = 50.0

    # El riesgo debe ser inversamente proporcional al bienestar en un rango lógico (0-100)
    riesgo = round(100 - promedio_general, 1)

    if promedio_general >= 70:
        color_est, estado = "#10B981", "🟢 Saludable"
    elif promedio_general >= 45:
        color_est, estado = "#F59E0B", "🟡 Estable / Alerta"
    else:
        color_est, estado = "#EF4444", "🔴 Crítico"

    st.markdown("### 🧠 KPIs de Bienestar Estudiantil")
    k1, k2, k3 = st.columns(3)
    
    with k1:
        st.markdown(f"""
        <div class='card' style='border-left: 5px solid #10B981;'>
            <p style='color:#64748B; font-size:13px; margin:0; font-weight:600;'>💚 ÍNDICE BIENESTAR GENERAL</p>
            <h2 style='margin:5px 0 0 0; color:#10B981;'>{promedio_general} / 100</h2>
        </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown(f"""
        <div class='card' style='border-left: 5px solid #EF4444;'>
            <p style='color:#64748B; font-size:13px; margin:0; font-weight:600;'>🚨 NIVEL RIESGO COLECTIVO</p>
            <h2 style='margin:5px 0 0 0; color:#EF4444;'>{riesgo}%</h2>
        </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
        <div class='card' style='border-left: 5px solid {color_est};'>
            <p style='color:#64748B; font-size:13px; margin:0; font-weight:600;'>📌 ESTADO GENERAL DE LA MUESTRA</p>
            <h2 style='margin:5px 0 0 0; color:{color_est};'>{estado}</h2>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    # =========================
    # SECCIÓN DE DISTRIBUCIÓN Y ANÁLISIS
    # =========================
    col_izq, col_der = st.columns([1.3, 1])

    with col_izq:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("<p style='font-weight:700; margin-top:0;'>📈 Distribución Dinámica de Datos</p>", unsafe_allow_html=True)
        
        # Filtramos las columnas que tengan "id" del selector para que el usuario no visualice barras planas sin sentido
        columnas_visibles = [c for c in df.columns if not any(p in c.lower() for p in ["id", "codigo", "dni"])]
        
        columna = st.selectbox(
            "Selecciona una variable para analizar su comportamiento:",
            columnas_visibles if columnas_visibles else df.columns
        )

        # Gráfico dinámico interactivo estilizado
        if df[columna].dtype == "object":
            grafico = df[columna].value_counts().head(10).reset_index()
            grafico.columns = [columna, "Cantidad"]
            fig = px.bar(
                grafico, x=columna, y="Cantidad",
                color="Cantidad", color_continuous_scale=["#2563EB", "#7C3AED"]
            )
        else:
            fig = px.histogram(
                df, x=columna, 
                color_discrete_sequence=["#2563EB"],
                nbins=20
            )
            
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=10, t=10, b=10), coloraxis_showscale=False
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with col_der:
        st.markdown("""
            <div class='card' style='height: 100%; min-height:430px;'>
                <h4 style='color:#2563EB; margin-top:0;'>📈 Análisis Estadístico Inteligente</h4>
                <p style='color:#475569; font-size:14px; line-height:1.6;'>
                Este módulo procesa de manera reactiva las dimensiones del archivo cargado para estructurar un perfil ejecutivo:
                </p>
                <div style='background-color:#F8FAFC; padding:12px; border-radius:8px; border-left:4px solid #7C3AED;'>
                    🔹 <b>Métricas de Control BI:</b> Monitoreo de nulos y volumen de muestras.<br><br>
                    🔹 <b>Normalización Exclusiva:</b> Descarte matemático automático de llaves primarias o índices estáticos (IDs).<br><br>
                    🔹 <b>Análisis de Frecuencias:</b> Desglose adaptativo según la naturaleza de la variable (Cualitativa / Cuantitativa).
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.write("")

    # =========================
    # 📋 RESUMEN ESTADÍSTICO EN ESPAÑOL Y LIMPIO
    # =========================
    st.markdown("### 📋 Resumen Estadístico Descriptivo")
    
    # Diccionario para traducir las métricas de Pandas al Español
    traducciones = {
        "count": "Total Registros",
        "mean": "Promedio (Media)",
        "std": "Desviación Estándar",
        "min": "Valor Mínimo",
        "25%": "Cuartil 25%",
        "50%": "Mediana (50%)",
        "75%": "Cuartil 75%",
        "max": "Valor Máximo",
        "unique": "Categorías Únicas",
        "top": "Valor Más Común",
        "freq": "Frecuencia del Común"
    }

    # Separamos las columnas numéricas reales (quitando IDs)
    cols_numericas = [c for c in df.select_dtypes(include=np.number).columns if not any(p in c.lower() for p in ["id", "codigo", "dni"])]
    
    if cols_numericas:
        st.markdown("#### 🔢 Variables Numéricas (Métricas de Negocio)")
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        # Generamos el describe numérico, redondeamos a 2 decimales y traducimos filas
        resumen_num = df[cols_numericas].describe().rename(index=traducciones)
        st.dataframe(resumen_num.style.format("{:.2f}"), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # Separamos las columnas de texto/categorías
    cols_texto = list(df.select_dtypes(include="object").columns)
    
    if cols_texto:
        st.markdown("#### 🔤 Variables de Texto (Categorías Cualitativas)")
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        # Generamos el describe para texto (contiene count, unique, top, freq) y traducimos filas
        resumen_txt = df[cols_texto].describe().rename(index=traducciones)
        st.dataframe(resumen_txt, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
# =========================
# 📊 DASHBOARD PRO (CONCURSO)
# =========================
# ==========================================
# 📊 DASHBOARD PREMIUM
# ==========================================
elif menu == "📊 Power BI":
    st.title("📊 Plataforma Integral de Analítica Universitaria — Power BI")
    st.subheader("Dashboard Ejecutivo de Monitoreo de Bienestar y Riesgo Académico")

    # 1. Verificar si existen datos cargados de manera ultra-segura
    datos_cargados = False
    if "archivos" in st.session_state:
        if st.session_state.archivos is not None:
            if len(st.session_state.archivos) > 0:
                datos_cargados = True

    # 2. Si NO hay datos reales en la memoria, le pedimos cargarlos
    if not datos_cargados:
        st.info("📂 Por favor, primero ingresa tus archivos en la pestaña 'Carga Inteligente' para ver el reporte real de tu tesis.")
    
    # 3. Si SÍ hay datos, hacemos el procesamiento directo
    else:
        try:
            dict_df = st.session_state.archivos
            
            # Identificar llaves de los archivos cargados
            k_est = [k for k in dict_df.keys() if "estudiante" in k.lower()][0]
            k_bien = [k for k in dict_df.keys() if "bienestar" in k.lower()][0]
            k_rend = [k for k in dict_df.keys() if "rendimiento" in k.lower()][0]
            k_ries = [k for k in dict_df.keys() if "riesgo" in k.lower()][0]
            
            # Copias de trabajo limpio
            df_e = dict_df[k_est].copy()
            df_b = dict_df[k_bien].copy()
            df_r = dict_df[k_rend].copy()
            df_g = dict_df[k_ries].copy()
            
            # Forzar tipo string en la columna de unión
            df_e["id_estudiante"] = df_e["id_estudiante"].astype(str).str.strip()
            df_b["id_estudiante"] = df_b["id_estudiante"].astype(str).str.strip()
            df_r["id_estudiante"] = df_r["id_estudiante"].astype(str).str.strip()
            df_g["id_estudiante"] = df_g["id_estudiante"].astype(str).str.strip()
            
            # Cruce de datos relacional directo
            m1 = pd.merge(df_e, df_b, on="id_estudiante", how="inner")
            m2 = pd.merge(m1, df_r, on="id_estudiante", how="inner", suffixes=('', '_rend'))
            df_bi = pd.merge(m2, df_g, on="id_estudiante", how="inner", suffixes=('', '_riesgo'))
            
            st.success(f"✅ Conexión relacional exitosa: Evaluando {len(df_bi)} estudiantes de la UCV.")
            
            # Mostrar tabla de datos real combinada para validar frente al jurado
            st.write("### 📋 Vista Previa del Modelo de Datos Integrado")
            st.dataframe(df_bi.head(10))
            
            # Mostrar métricas básicas e infaltables
            c1, c2, c3 = st.columns(3)
            with c1:
                st.metric("Total Alumnos", len(df_bi))
            with c2:
                prom_real = round(pd.to_numeric(df_bi["promedio_general"], errors='coerce').mean(), 2)
                st.metric("Promedio General", prom_real)
            with c3:
                bien_real = round(pd.to_numeric(df_bi["bienestar_general"], errors='coerce').mean(), 2)
                st.metric("Bienestar Promedio", bien_real)
                
        except Exception as error_interno:
            st.error(f"⚠️ Error al cruzar los archivos: {error_interno}")
            st.warning("Asegúrate de que los 4 archivos tengan la columna 'id_estudiante'.")