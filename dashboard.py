"""
Dashboard interactivo para análisis de malnutrición en menores de 5 años - Bogotá
Ejecutar con: streamlit run dashboard.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from limpieza_analisis import cargar_datos, limpiar_datos, generar_resumen_limpieza, generar_insights
from analisis_corabastos import (
    extraer_salario_minimo, extraer_todos_los_boletines,
    calcular_costo_canasta, generar_plan_nutricional,
    ranking_productos_economicos, evolucion_precios_clave,
    verificar_10_mandamientos, CANASTA_BASICA_NINO,
)

# ──────────────────────────────────────────────
# Configuración de la página
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="Malnutrición infantil - Bogotá",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────
# Carga y limpieza de datos (cacheado)
# ──────────────────────────────────────────────
@st.cache_data
def obtener_datos():
    df_raw = cargar_datos()
    df = limpiar_datos(df_raw)
    resumen = generar_resumen_limpieza(df_raw, df)
    insights = generar_insights(df)
    return df_raw, df, resumen, insights

@st.cache_data
def obtener_datos_corabastos():
    df_precios = extraer_todos_los_boletines()
    df_salario = extraer_salario_minimo()
    canasta = calcular_costo_canasta(df_precios)
    plan = generar_plan_nutricional(df_precios, df_salario)
    ranking = ranking_productos_economicos(df_precios)
    evolucion = evolucion_precios_clave(df_precios)
    return df_precios, df_salario, canasta, plan, ranking, evolucion


df_raw, df, resumen, insights = obtener_datos()
df_precios, df_salario, canasta, plan, ranking, evolucion = obtener_datos_corabastos()
loc = df[~df["es_total_bogota"]].copy()
bog = df[df["es_total_bogota"]].copy()

# Paleta de colores
COLORES = px.colors.qualitative.Set2
COLOR_BUENO = "#2ecc71"
COLOR_MALO = "#e74c3c"
COLOR_NEUTRO = "#3498db"
COLOR_ALERTA = "#f39c12"

# ──────────────────────────────────────────────
# Sidebar
# ──────────────────────────────────────────────
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/8/84/Escudo_de_Bogot%C3%A1.svg/120px-Escudo_de_Bogot%C3%A1.svg.png", width=80)
    st.title("🔍 Filtros")

    # Selector de sección
    seccion = st.radio(
        "Navegación",
        ["🏠 Resumen General", "🧹 Proceso de Limpieza", "💡 Insights",
         "📈 Tendencias", "🗺️ Comparativa Local",
         "🛒 Precios Corabastos", "💰 Salario vs Canasta",
         "🥗 Plan Nutricional", "📜 10 Mandamientos",
         "📋 Datos Crudos"],
        index=0,
    )

    st.divider()

    # Filtros globales
    localidades_disponibles = sorted(loc["localidad"].unique())
    # Quitar Sin Información por defecto
    default_locs = [l for l in localidades_disponibles if l not in ("Sin Información", "Sumapaz")]

    anios = sorted(df["anio"].dropna().unique())
    rango_anios = st.select_slider(
        "Rango de años",
        options=anios,
        value=(anios[0], anios[-1]),
    )

    localidades_sel = st.multiselect(
        "Localidades",
        options=localidades_disponibles,
        default=default_locs,
    )

    st.divider()
    st.caption("📊 Observatorio de Salud de Bogotá | Datos de malnutrición en menores de 5 años")
    st.caption(f"Periodo: {anios[0]} - {anios[-1]}")

# Filtrar datos según selección
mask = (
    (loc["anio"] >= rango_anios[0])
    & (loc["anio"] <= rango_anios[1])
    & (loc["localidad"].isin(localidades_sel))
)
df_filtrado = loc[mask].copy()
bog_filtrado = bog[(bog["anio"] >= rango_anios[0]) & (bog["anio"] <= rango_anios[1])].copy()


# ──────────────────────────────────────────────
# SECCIÓN: Resumen General
# ──────────────────────────────────────────────
if seccion == "🏠 Resumen General":
    st.title("📊 Análisis de Malnutrición Infantil en Bogotá")
    st.markdown("**Observatorio de Salud de Bogotá — Menores de 5 años**")
    st.info(
        "Este dashboard presenta el análisis de datos de malnutrición en niños y niñas menores de 5 años "
        "en las localidades de Bogotá. Los datos provienen del Observatorio de Salud de Bogotá (OSB) y "
        "abarcan el periodo 2015–2025. Se evalúan indicadores como desnutrición global, desnutrición aguda, "
        "exceso de peso (sobrepeso + obesidad) y talla baja para la edad (desnutrición crónica). "
        "Los deltas (▲▼) comparan el último año con el anterior: en rojo si empeoró, en verde si mejoró."
    )
    st.divider()

    # KPIs del último año
    ultimo_bog = bog.sort_values("anio").iloc[-1]
    penultimo_bog = bog.sort_values("anio").iloc[-2]

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric(
            "Población evaluada",
            f"{ultimo_bog['total_poblacion']:,.0f}",
            delta=f"{ultimo_bog['total_poblacion'] - penultimo_bog['total_poblacion']:+,.0f}",
        )
    with col2:
        st.metric(
            "Desnutrición global",
            f"{ultimo_bog['prop_dnt_global']}%",
            delta=f"{ultimo_bog['prop_dnt_global'] - penultimo_bog['prop_dnt_global']:+.1f} pp",
            delta_color="inverse",
        )
    with col3:
        st.metric(
            "DNT aguda severa",
            f"{ultimo_bog['prop_dnt_aguda_severa']}%",
            delta=f"{ultimo_bog['prop_dnt_aguda_severa'] - penultimo_bog['prop_dnt_aguda_severa']:+.1f} pp",
            delta_color="inverse",
        )
    with col4:
        st.metric(
            "Exceso de peso",
            f"{ultimo_bog['prop_exceso_peso']:.1f}%",
            delta=f"{ultimo_bog['prop_exceso_peso'] - penultimo_bog['prop_exceso_peso']:+.1f} pp",
            delta_color="inverse",
        )
    with col5:
        st.metric(
            "Talla baja",
            f"{ultimo_bog['prop_talla_baja']}%",
            delta=f"{ultimo_bog['prop_talla_baja'] - penultimo_bog['prop_talla_baja']:+.1f} pp",
            delta_color="inverse",
        )

    st.divider()

    # Gráfico principal: Tendencia temporal de indicadores clave en Bogotá
    col_left, col_right = st.columns([3, 2])

    with col_left:
        st.subheader("Evolución de indicadores clave — Bogotá")
        st.caption(
            "📌 Este gráfico muestra cómo han cambiado los 4 indicadores principales de malnutrición "
            "a lo largo de los años a nivel de toda Bogotá. Permite identificar si hay mejoras o "
            "retrocesos sostenidos en el tiempo. La desnutrición global mide el bajo peso para la edad, "
            "mientras que la talla baja refleja desnutrición crónica (efecto acumulado)."
        )
        fig_tend = go.Figure()
        indicadores = {
            "prop_dnt_global": ("Desnutrición global", COLOR_MALO),
            "prop_exceso_peso": ("Exceso de peso", COLOR_ALERTA),
            "prop_talla_baja": ("Talla baja", "#9b59b6"),
            "prop_dnt_aguda_severa": ("DNT aguda severa", "#c0392b"),
        }
        for col_name, (label, color) in indicadores.items():
            fig_tend.add_trace(go.Scatter(
                x=bog_filtrado["anio"],
                y=bog_filtrado[col_name],
                mode="lines+markers",
                name=label,
                line=dict(color=color, width=2.5),
                marker=dict(size=7),
            ))
        fig_tend.update_layout(
            yaxis_title="Proporción (%)", xaxis_title="Año",
            hovermode="x unified", height=420,
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
        )
        st.plotly_chart(fig_tend, width="stretch")

    with col_right:
        st.subheader("Distribución actual por indicador")
        st.caption(
            "📌 Los diagramas de caja muestran cómo se distribuyen los valores entre las localidades "
            "en el último año. La línea central es la mediana, la caja cubre el 50% central de los datos, "
            "y los puntos fuera de los bigotes son localidades con valores atípicos (outliers). "
            "El rombo (◇) indica la media."
        )
        ultimo_anio_num = df_filtrado["anio"].max()
        ult_data = df_filtrado[df_filtrado["anio"] == ultimo_anio_num]

        indicadores_box = ["prop_dnt_global", "prop_exceso_peso", "prop_talla_baja", "prop_riesgo_sobrepeso"]
        labels_box = ["DNT global", "Exceso peso", "Talla baja", "Riesgo sobrepeso"]

        fig_box = go.Figure()
        for col_name, label in zip(indicadores_box, labels_box):
            fig_box.add_trace(go.Box(
                y=ult_data[col_name], name=label, boxmean=True
            ))
        fig_box.update_layout(yaxis_title="Proporción (%)", height=420, showlegend=False)
        st.plotly_chart(fig_box, width="stretch")

    # Mapa de calor: localidades × años
    st.subheader("Mapa de calor — Desnutrición global por localidad y año")
    st.caption(
        "📌 El mapa de calor permite visualizar en una sola imagen la desnutrición global (%) "
        "de cada localidad en cada año. Los colores más oscuros (rojos) indican mayor proporción "
        "de desnutrición. Las localidades están ordenadas de mayor a menor según el último año, "
        "lo que facilita identificar las zonas más críticas de forma rápida."
    )
    pivot = df_filtrado.pivot_table(
        values="prop_dnt_global", index="localidad", columns="anio", aggfunc="first"
    )
    pivot = pivot.sort_values(by=pivot.columns[-1], ascending=False)

    fig_heat = px.imshow(
        pivot, color_continuous_scale="YlOrRd",
        labels=dict(x="Año", y="Localidad", color="% DNT Global"),
        aspect="auto", height=600,
    )
    fig_heat.update_xaxes(dtick=1)
    st.plotly_chart(fig_heat, width="stretch")


# ──────────────────────────────────────────────
# SECCIÓN: Proceso de Limpieza
# ──────────────────────────────────────────────
elif seccion == "🧹 Proceso de Limpieza":
    st.title("🧹 Proceso de Limpieza de Datos")
    st.info(
        "La limpieza de datos es un paso fundamental antes de cualquier análisis. Aquí se documentan "
        "todos los pasos realizados para transformar el dataset crudo en uno listo para analizar. "
        "El dataset original tiene separador ';' y usa comas como decimal (formato europeo/latino). "
        "Se renombraron columnas, se corrigieron tipos, se validaron rangos y se crearon indicadores compuestos."
    )
    st.divider()

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Filas originales", resumen["filas_originales"])
        st.metric("Filas limpias", resumen["filas_limpias"])
    with col2:
        st.metric("Columnas originales", resumen["columnas_originales"])
        st.metric("Columnas limpias", resumen["columnas_limpias"])
    with col3:
        st.metric("Valores nulos (original)", resumen["nulos_originales"])
        st.metric("Valores nulos (limpio)", resumen["nulos_limpios"])

    st.divider()

    st.subheader("Pasos de limpieza realizados")
    pasos = [
        ("1. Renombrar columnas", "Se renombraron las 28 columnas originales a nombres más cortos y estandarizados en español."),
        ("2. Corrección de tipos de datos", "Se convirtieron valores decimales con coma (,) a punto (.) y se limpió el año '2025pp' → 2025."),
        ("3. Tratamiento de nulos", "Se verificaron valores nulos y se mantuvieron como NaN para transparencia."),
        ("4. Estandarización de localidades", "Se normalizaron nombres: capitalización consistente (Title Case) y 'Sin Informacion' → 'Sin Información'."),
        ("5. Separación de totales", "Se marcaron las filas de 'Bogotá (Total)' para separarlas del análisis por localidad."),
        ("6. Validación de proporciones", "Se verificó que todas las proporciones estén entre 0% y 100%."),
        ("7. Indicadores compuestos", "Se crearon: 'Exceso de peso' (sobrepeso + obesidad) y 'DNT total' (aguda severa + moderada)."),
        ("8. Marcado de datos preliminares", "Se identificó 2025 como año con datos preliminares (2025pp)."),
    ]
    for titulo, desc in pasos:
        with st.expander(titulo):
            st.write(desc)

    st.divider()

    # Mostrar antes/después
    st.subheader("Vista previa: Datos originales vs. Limpios")
    tab1, tab2 = st.tabs(["📄 Original", "✅ Limpio"])
    with tab1:
        st.dataframe(df_raw.head(20), width="stretch")
    with tab2:
        st.dataframe(df.head(20), width="stretch")

    st.subheader("Estadísticas descriptivas del dataset limpio")
    st.caption(
        "📌 La tabla muestra estadísticas resumen de cada columna numérica: conteo, media, desviación estándar, "
        "mínimo, cuartiles (25%, 50%, 75%) y máximo. Esto ayuda a detectar posibles errores, "
        "valores extremos o distribuciones inesperadas en los datos."
    )
    st.dataframe(df.describe().round(2), width="stretch")


# ──────────────────────────────────────────────
# SECCIÓN: Insights
# ──────────────────────────────────────────────
elif seccion == "💡 Insights":
    st.title("💡 Insights del Análisis")
    st.info(
        "Los **insights** son los hallazgos más relevantes que se extraen del análisis de datos. "
        "Cada insight incluye una explicación textual y una visualización interactiva que lo respalda. "
        "Se generaron automáticamente comparando tendencias temporales, rankings de localidades, "
        "correlaciones entre indicadores y la evolución de cada zona. Los datos cuentan una historia: "
        "léelos de arriba a abajo para entender el panorama completo de la malnutrición infantil en Bogotá."
    )
    st.divider()

    for i, ins in enumerate(insights):
        with st.container():
            st.subheader(ins["titulo"])
            st.markdown(ins["descripcion"])

            # Visualización específica según tipo de insight
            if ins["tipo"] == "tendencia" and "prop_dnt_global" in ins["datos"].columns:
                st.caption(
                    "📌 Gráfico de líneas: muestra la evolución año a año de cada indicador para el total de Bogotá. "
                    "Las pendientes descendentes indican mejora y las ascendentes, deterioro."
                )
                fig = go.Figure()
                for col_name in ins["datos"].columns:
                    if col_name != "anio" and col_name != "total_poblacion":
                        fig.add_trace(go.Scatter(
                            x=ins["datos"]["anio"], y=ins["datos"][col_name],
                            mode="lines+markers", name=col_name.replace("prop_", "").replace("_", " ").title()
                        ))
                fig.update_layout(yaxis_title="%", xaxis_title="Año", height=350)
                st.plotly_chart(fig, width="stretch")

            elif ins["tipo"] == "ranking":
                st.dataframe(ins["datos"].reset_index(drop=True), width="stretch")

            elif ins["tipo"] == "comparacion" and "prop_dnt_global" in ins["datos"].columns:
                st.caption(
                    "📌 Gráfico de dispersión: cada burbuja es una localidad. El eje X muestra exceso de peso "
                    "y el eje Y desnutrición global. El tamaño de la burbuja indica la población. "
                    "Localidades en la esquina superior izquierda tienen más desnutrición que exceso de peso."
                )
                data_vis = ins["datos"].copy()
                fig = px.scatter(
                    data_vis, x="prop_exceso_peso", y="prop_dnt_global",
                    text="localidad", size="total_poblacion",
                    color="prop_dnt_global", color_continuous_scale="YlOrRd",
                    labels={"prop_exceso_peso": "Exceso de peso (%)", "prop_dnt_global": "Desnutrición global (%)"},
                    height=450,
                )
                fig.update_traces(textposition="top center", textfont_size=9)
                st.plotly_chart(fig, width="stretch")

            elif ins["tipo"] == "comparacion" and "cambio_pp" in ins["datos"].columns:
                st.caption(
                    "📌 Barras horizontales: cada barra muestra el cambio en puntos porcentuales (pp) de desnutrición "
                    "global entre el primer y último año disponible. Las barras verdes a la izquierda indican mejora "
                    "(reducción de desnutrición). Las barras rojas a la derecha indican empeoramiento."
                )
                data_vis = ins["datos"].sort_values("cambio_pp")
                colors = [COLOR_BUENO if v < 0 else COLOR_MALO for v in data_vis["cambio_pp"]]
                fig = go.Figure(go.Bar(
                    x=data_vis["cambio_pp"], y=data_vis["localidad"],
                    orientation="h", marker_color=colors,
                    text=[f"{v:+.1f} pp" for v in data_vis["cambio_pp"]],
                    textposition="outside",
                ))
                fig.update_layout(
                    xaxis_title="Cambio en puntos porcentuales",
                    yaxis_title="", height=500,
                    title="Cambio en desnutrición global (primer año vs último año)",
                )
                st.plotly_chart(fig, width="stretch")

            elif ins["tipo"] == "tendencia" and "total_poblacion" in ins["datos"].columns:
                st.caption(
                    "📌 Gráfico de barras: muestra cuántos menores de 5 años fueron evaluados cada año. "
                    "Un mayor número indica mayor cobertura del sistema de vigilancia nutricional. "
                    "Cambios bruscos pueden deberse a ampliación de programas o eventos como la pandemia."
                )
                fig = px.bar(
                    ins["datos"], x="anio", y="total_poblacion",
                    labels={"total_poblacion": "Población", "anio": "Año"},
                    color_discrete_sequence=[COLOR_NEUTRO],
                    text="total_poblacion",
                    height=350,
                )
                fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
                fig.update_layout(yaxis_title="Nº de menores evaluados")
                st.plotly_chart(fig, width="stretch")

            elif ins["tipo"] == "correlacion":
                st.caption(
                    "📌 Matriz de correlación: los valores van de -1 (correlación negativa perfecta) a +1 "
                    "(correlación positiva perfecta). Los colores azules indican correlación positiva "
                    "y los rojos, negativa. Valores cercanos a 0 indican poca relación entre las variables. "
                    "Esto ayuda a entender qué indicadores se mueven juntos."
                )
                fig = px.imshow(
                    ins["datos"].round(2),
                    text_auto=True, color_continuous_scale="RdBu_r",
                    zmin=-1, zmax=1, height=450,
                )
                st.plotly_chart(fig, width="stretch")

            st.divider()


# ──────────────────────────────────────────────
# SECCIÓN: Tendencias
# ──────────────────────────────────────────────
elif seccion == "📈 Tendencias":
    st.title("📈 Tendencias Temporales")
    st.info(
        "En esta sección puedes explorar la evolución de **cualquier indicador** de malnutrición "
        "a lo largo del tiempo, desglosado por localidad. Selecciona el indicador que te interese "
        "y el tipo de gráfico. La línea negra punteada representa el promedio de Bogotá, lo que "
        "permite comparar si cada localidad está por encima o por debajo de la media distrital."
    )
    st.divider()

    # Selector de indicador
    indicador_opciones = {
        "Desnutrición global (%)": "prop_dnt_global",
        "Exceso de peso (%)": "prop_exceso_peso",
        "Obesidad (%)": "prop_obesidad",
        "Sobrepeso (%)": "prop_sobrepeso",
        "Riesgo de sobrepeso (%)": "prop_riesgo_sobrepeso",
        "DNT aguda severa (%)": "prop_dnt_aguda_severa",
        "DNT aguda moderada (%)": "prop_dnt_aguda_moderada",
        "Talla baja (%)": "prop_talla_baja",
        "Riesgo talla baja (%)": "prop_riesgo_talla_baja",
        "Peso adecuado edad (%)": "prop_peso_adecuado_edad",
        "Peso adecuado talla (%)": "prop_peso_adecuado_talla",
        "Talla adecuada edad (%)": "prop_talla_adecuada",
    }

    col_sel1, col_sel2 = st.columns(2)
    with col_sel1:
        indicador_sel = st.selectbox("Indicador", list(indicador_opciones.keys()))
    with col_sel2:
        tipo_grafico = st.radio("Tipo de gráfico", ["Líneas", "Áreas"], horizontal=True)

    col_ind = indicador_opciones[indicador_sel]

    # Gráfico de líneas por localidad
    st.subheader(f"Evolución de {indicador_sel} por localidad")
    st.caption(
        "📌 Cada línea/área de color representa una localidad. La línea negra punteada es el total de Bogotá. "
        "Pasa el cursor sobre el gráfico para ver valores exactos. Puedes hacer clic en la leyenda para "
        "ocultar/mostrar localidades específicas y hacer zoom arrastrando sobre el gráfico."
    )

    if tipo_grafico == "Líneas":
        fig = px.line(
            df_filtrado, x="anio", y=col_ind, color="localidad",
            markers=True,
            labels={col_ind: indicador_sel, "anio": "Año", "localidad": "Localidad"},
            height=500,
        )
    else:
        fig = px.area(
            df_filtrado, x="anio", y=col_ind, color="localidad",
            labels={col_ind: indicador_sel, "anio": "Año", "localidad": "Localidad"},
            height=500,
        )

    # Agregar línea de Bogotá total
    fig.add_trace(go.Scatter(
        x=bog_filtrado["anio"], y=bog_filtrado[col_ind],
        mode="lines+markers", name="Bogotá (Total)",
        line=dict(color="black", width=3, dash="dash"),
        marker=dict(size=8),
    ))
    fig.update_layout(hovermode="x unified")
    st.plotly_chart(fig, width="stretch")

    # Tabla comparativa
    st.subheader("Tabla comparativa por año")
    st.caption(
        "📌 Tabla de valores del indicador seleccionado por localidad y año. Los colores van de amarillo "
        "(menor) a rojo (mayor), lo que permite identificar rápidamente las localidades y años más críticos."
    )
    pivot_tend = df_filtrado.pivot_table(
        values=col_ind, index="localidad", columns="anio", aggfunc="first"
    )
    pivot_tend.columns = [str(int(c)) for c in pivot_tend.columns]
    st.dataframe(
        pivot_tend.style.format("{:.1f}").background_gradient(cmap="YlOrRd", axis=1),
        width="stretch", height=500,
    )


# ──────────────────────────────────────────────
# SECCIÓN: Comparativa Local
# ──────────────────────────────────────────────
elif seccion == "🗺️ Comparativa Local":
    st.title("🗺️ Comparativa entre Localidades")
    st.info(
        "Esta sección permite comparar las localidades de Bogotá entre sí para un año específico. "
        "Se muestran barras para desnutrición y exceso de peso, un gráfico radar para comparar perfiles "
        "nutricionales completos, y una tabla resumen con todos los indicadores clave. "
        "La línea punteada en las barras indica el promedio de Bogotá."
    )
    st.divider()

    anio_comp = st.select_slider("Seleccionar año", options=sorted(df_filtrado["anio"].unique()), value=df_filtrado["anio"].max())
    data_anio = df_filtrado[df_filtrado["anio"] == anio_comp].sort_values("localidad")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🔴 Desnutrición global por localidad")
        st.caption(
            "📌 Porcentaje de menores con bajo peso para la edad. La línea roja punteada es el promedio "
            "de Bogotá. Localidades a la derecha de la línea están peor que el promedio."
        )
        fig_dnt = px.bar(
            data_anio.sort_values("prop_dnt_global", ascending=True),
            x="prop_dnt_global", y="localidad",
            orientation="h", color="prop_dnt_global",
            color_continuous_scale="YlOrRd",
            labels={"prop_dnt_global": "Desnutrición global (%)", "localidad": ""},
            height=550,
        )
        # Línea de promedio Bogotá
        prom_bog = bog_filtrado[bog_filtrado["anio"] == anio_comp]["prop_dnt_global"].values
        if len(prom_bog) > 0:
            fig_dnt.add_vline(x=prom_bog[0], line_dash="dash", line_color="red",
                              annotation_text=f"Bogotá: {prom_bog[0]}%")
        st.plotly_chart(fig_dnt, width="stretch")

    with col2:
        st.subheader("🟠 Exceso de peso por localidad")
        st.caption(
            "📌 Suma de sobrepeso + obesidad. La línea naranja punteada es el promedio de Bogotá. "
            "Localidades a la derecha tienen más exceso de peso que el promedio distrital."
        )
        fig_exc = px.bar(
            data_anio.sort_values("prop_exceso_peso", ascending=True),
            x="prop_exceso_peso", y="localidad",
            orientation="h", color="prop_exceso_peso",
            color_continuous_scale="YlOrBr",
            labels={"prop_exceso_peso": "Exceso de peso (%)", "localidad": ""},
            height=550,
        )
        prom_exc = bog_filtrado[bog_filtrado["anio"] == anio_comp]["prop_exceso_peso"].values
        if len(prom_exc) > 0:
            fig_exc.add_vline(x=prom_exc[0], line_dash="dash", line_color="orange",
                              annotation_text=f"Bogotá: {prom_exc[0]:.1f}%")
        st.plotly_chart(fig_exc, width="stretch")

    # Gráfico radar comparativo
    st.subheader("🕸️ Perfil nutricional por localidad (radar)")
    st.caption(
        "📌 El gráfico radar muestra 6 indicadores a la vez para cada localidad seleccionada. "
        "Cuanto más se expande la forma hacia afuera, peores son los indicadores de esa localidad. "
        "Es útil para comparar perfiles nutricionales completos entre zonas y detectar fortalezas/debilidades."
    )
    locs_radar = st.multiselect(
        "Seleccionar localidades a comparar (máx. 5)",
        options=data_anio["localidad"].tolist(),
        default=data_anio.nlargest(3, "prop_dnt_global")["localidad"].tolist(),
        max_selections=5,
    )

    if locs_radar:
        categorias = ["DNT global", "Exceso peso", "Talla baja",
                       "DNT aguda severa", "Riesgo sobrepeso", "Riesgo DNT"]
        cols_radar = ["prop_dnt_global", "prop_exceso_peso", "prop_talla_baja",
                      "prop_dnt_aguda_severa", "prop_riesgo_sobrepeso", "prop_riesgo_dnt"]

        fig_radar = go.Figure()
        for loc_name in locs_radar:
            row = data_anio[data_anio["localidad"] == loc_name]
            if len(row) > 0:
                vals = [row[c].values[0] for c in cols_radar]
                fig_radar.add_trace(go.Scatterpolar(
                    r=vals + [vals[0]],
                    theta=categorias + [categorias[0]],
                    name=loc_name,
                    fill="toself", opacity=0.5,
                ))
        fig_radar.update_layout(
            polar=dict(radialaxis=dict(visible=True)),
            height=500,
        )
        st.plotly_chart(fig_radar, width="stretch")

    # Tabla resumen del año
    st.subheader(f"Tabla resumen — {anio_comp}")
    st.caption(
        "📌 Tabla con todos los indicadores clave por localidad para el año seleccionado. "
        "Los colores de fondo resaltan los valores: rojo oscuro = más desnutrición, "
        "naranja oscuro = más exceso de peso, verde oscuro = más peso adecuado. "
        "Puedes ordenar haciendo clic en los encabezados de columna."
    )
    cols_tabla = ["localidad", "total_poblacion", "prop_dnt_global", "prop_exceso_peso",
                  "prop_talla_baja", "prop_dnt_aguda_severa", "prop_peso_adecuado_edad"]
    labels_tabla = ["Localidad", "Población", "DNT Global (%)", "Exceso Peso (%)",
                    "Talla Baja (%)", "DNT Aguda Severa (%)", "Peso Adecuado (%)"]
    tabla = data_anio[cols_tabla].copy()
    tabla.columns = labels_tabla
    tabla = tabla.sort_values("DNT Global (%)", ascending=False)
    st.dataframe(
        tabla.style.background_gradient(subset=["DNT Global (%)"], cmap="YlOrRd")
        .background_gradient(subset=["Exceso Peso (%)"], cmap="YlOrBr")
        .background_gradient(subset=["Peso Adecuado (%)"], cmap="YlGn")
        .format({"Población": "{:,.0f}", "DNT Global (%)": "{:.1f}", "Exceso Peso (%)": "{:.1f}",
                 "Talla Baja (%)": "{:.1f}", "DNT Aguda Severa (%)": "{:.1f}", "Peso Adecuado (%)": "{:.1f}"}),
        width="stretch", height=500,
    )


# ──────────────────────────────────────────────
# SECCIÓN: Precios Corabastos
# ──────────────────────────────────────────────
elif seccion == "🛒 Precios Corabastos":
    st.title("🛒 Precios de Alimentos - Corabastos")
    st.info(
        "Datos extraídos de **11 boletines oficiales de precios de Corabastos** "
        "(octubre 2024 – febrero 2026). Los precios son por kilo o unidad equivalente "
        "y representan costos mayoristas reales en la principal central de abastos de Bogotá."
    )

    if df_precios.empty:
        st.warning("No se pudieron cargar los datos de Corabastos.")
    else:
        # KPIs
        c1, c2, c3, c4 = st.columns(4)
        n_productos = df_precios["producto"].nunique()
        n_boletines = df_precios["archivo"].nunique()
        n_categorias = df_precios["categoria"].nunique()
        periodo_txt = f"{df_precios['anio_mes'].min()} → {df_precios['anio_mes'].max()}"
        c1.metric("📦 Productos únicos", n_productos)
        c2.metric("📄 Boletines analizados", n_boletines)
        c3.metric("🏷️ Categorías", n_categorias)
        c4.metric("📅 Período", periodo_txt)

        st.divider()

        # Distribución de precios por categoría
        st.subheader("Distribución de precios por categoría")
        st.caption("Cada caja muestra la dispersión de precios ($/kg) dentro de su categoría. "
                   "El ancho indica variabilidad; la línea central es la mediana.")
        fig_box = px.box(
            df_precios, x="categoria", y="valor_kilo",
            color="categoria",
            title="Rango de precios por kilo según categoría de alimento",
            labels={"valor_kilo": "Precio por Kilo ($)", "categoria": "Categoría"},
            color_discrete_sequence=COLORES,
        )
        fig_box.update_layout(showlegend=False, xaxis_tickangle=-30)
        st.plotly_chart(fig_box, width="stretch")

        # Evolución de productos clave
        st.subheader("📈 Evolución de precios de productos clave")
        st.caption("Seguimiento mensual de los alimentos más relevantes para la nutrición infantil. "
                   "Permite identificar tendencias de encarecimiento o abaratamiento.")
        if not evolucion.empty:
            prods_disp = sorted(evolucion["producto"].unique())
            prods_sel = st.multiselect(
                "Seleccionar productos",
                prods_disp,
                default=prods_disp[:6],
            )
            if prods_sel:
                evo_filt = evolucion[evolucion["producto"].isin(prods_sel)]
                fig_evo = px.line(
                    evo_filt, x="anio_mes", y="valor_kilo", color="producto",
                    title="Evolución de precios por kilo",
                    labels={"valor_kilo": "$/kg", "anio_mes": "Período"},
                    markers=True,
                )
                st.plotly_chart(fig_evo, width="stretch")

        # Top productos más baratos por categoría
        st.subheader("🏆 Productos más económicos por categoría")
        st.caption("Ranking de los alimentos más accesibles en la última fecha disponible. "
                   "Útil para diseñar dietas nutritivas de bajo costo.")
        if not ranking.empty:
            cat_sel = st.selectbox("Categoría", sorted(ranking["categoria"].unique()))
            rank_cat = ranking[ranking["categoria"] == cat_sel].head(10)
            fig_rank = px.bar(
                rank_cat, x="valor_kilo", y="producto", orientation="h",
                title=f"Top 10 más económicos en {cat_sel}",
                labels={"valor_kilo": "$/kg", "producto": ""},
                color="valor_kilo",
                color_continuous_scale="Greens_r",
            )
            fig_rank.update_layout(yaxis=dict(autorange="reversed"))
            st.plotly_chart(fig_rank, width="stretch")

        # Tabla exploratoria
        with st.expander("📋 Ver datos crudos de Corabastos"):
            st.dataframe(
                df_precios[["fecha", "categoria", "producto", "valor_kilo", "archivo"]]
                .sort_values(["fecha", "categoria", "producto"]),
                width="stretch",
                height=400,
            )


# ──────────────────────────────────────────────
# SECCIÓN: Salario vs Canasta
# ──────────────────────────────────────────────
elif seccion == "💰 Salario vs Canasta":
    st.title("💰 Salario Mínimo vs. Canasta Alimentaria")
    st.info(
        "Comparación entre el **salario mínimo legal vigente** (con auxilio de transporte) "
        "y el **costo estimado de la canasta básica alimentaria** para una familia tipo "
        "(2 adultos + 2 niños). Los precios provienen de Corabastos y el costo se calcula "
        "con una canasta diseñada según requerimientos nutricionales de la OMS para menores de 5 años."
    )

    # Salario mínimo histórico
    st.subheader("📊 Evolución del Salario Mínimo (2015-2026)")
    st.caption("El salario mínimo con auxilio de transporte ha pasado de ~$718K (2015) a $2M (2026). "
               "Se muestra también el presupuesto estimado para alimentación (45% del ingreso, según parámetros ONU para hogares vulnerables en LatAm).")
    fig_sal = make_subplots(specs=[[{"secondary_y": True}]])
    fig_sal.add_trace(
        go.Bar(
            x=df_salario["anio"], y=df_salario["total_con_auxilio"],
            name="Salario + auxilio", marker_color=COLOR_NEUTRO, opacity=0.7,
        ),
        secondary_y=False,
    )
    fig_sal.add_trace(
        go.Scatter(
            x=df_salario["anio"], y=df_salario["presupuesto_alimentacion_mensual"],
            name="Presupuesto alimentación (45%)",
            line=dict(color=COLOR_ALERTA, width=3, dash="dot"),
            mode="lines+markers",
        ),
        secondary_y=False,
    )
    fig_sal.update_layout(
        title="Salario mínimo mensual con auxilio de transporte",
        xaxis_title="Año", yaxis_title="Pesos colombianos ($)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    st.plotly_chart(fig_sal, width="stretch")

    st.divider()

    # Costo canasta vs salario
    st.subheader("🛒 Costo de la Canasta Básica vs. Ingreso Disponible")
    st.caption("La canasta básica nutricional se calcula con los precios reales de Corabastos "
               "para cubrir los grupos alimenticios recomendados por la OMS. Se muestra tanto "
               "la canasta del niño como la de la familia completa.")
    if not canasta.empty:
        c1, c2, c3 = st.columns(3)
        ultimo = canasta.iloc[-1]
        sal_actual = df_salario[df_salario["anio"] == df_salario["anio"].max()].iloc[0]
        pct = (ultimo["costo_canasta_familia_mensual"] / sal_actual["total_con_auxilio"] * 100)

        c1.metric(
            "Canasta niño/mes",
            f"${ultimo['costo_canasta_nino_mensual']:,.0f}",
            help="Costo mensual de alimentación adecuada para un niño de 1-5 años",
        )
        c2.metric(
            "Canasta familia/mes",
            f"${ultimo['costo_canasta_familia_mensual']:,.0f}",
            help="Familia tipo: 2 adultos + 2 niños menores de 5 años",
        )
        c3.metric(
            "% del salario mínimo",
            f"{pct:.1f}%",
            delta=f"{'⚠️ Crítico' if pct > 50 else '✅ Dentro del rango'}",
            delta_color="inverse" if pct > 50 else "normal",
        )

        # Gráfico de barras agrupadas
        canasta_melt = canasta.melt(
            id_vars="periodo",
            value_vars=["costo_canasta_nino_mensual", "costo_canasta_familia_mensual"],
            var_name="tipo", value_name="costo",
        )
        canasta_melt["tipo"] = canasta_melt["tipo"].map({
            "costo_canasta_nino_mensual": "Niño (1-5 años)",
            "costo_canasta_familia_mensual": "Familia (4 personas)",
        })
        fig_canasta = px.bar(
            canasta_melt, x="periodo", y="costo", color="tipo",
            barmode="group",
            title="Costo mensual de la canasta básica nutricional",
            labels={"costo": "Costo ($)", "periodo": "Período", "tipo": ""},
            color_discrete_sequence=[COLOR_BUENO, COLOR_NEUTRO],
        )
        # Añadir línea de presupuesto alimentario
        fig_canasta.add_hline(
            y=sal_actual["presupuesto_alimentacion_mensual"],
            line_dash="dash", line_color=COLOR_ALERTA,
            annotation_text=f"Presupuesto alim. ({sal_actual['anio']:.0f}): ${sal_actual['presupuesto_alimentacion_mensual']:,.0f}",
        )
        st.plotly_chart(fig_canasta, width="stretch")

        # Desglose por grupo alimenticio
        st.subheader("📊 Desglose del costo de la canasta (último período)")
        st.caption("Muestra cuánto pesa cada grupo de alimentos en el costo total. "
                   "La proteína animal y los lácteos suelen ser los más costosos.")
        grupos = list(CANASTA_BASICA_NINO.keys())
        costos_grupo = []
        cols_detalle = [c for c in canasta.columns if c.startswith("costo_") and c != "costo_canasta_nino_semanal"
                        and "canasta" not in c]
        for col in cols_detalle:
            grupo_nombre = col.replace("costo_", "").replace("_", "/").title()
            val = ultimo.get(col, 0)
            if val and val > 0:
                costos_grupo.append({"Grupo": grupo_nombre, "$/kg (mediana)": val})

        if costos_grupo:
            df_desglose = pd.DataFrame(costos_grupo).sort_values("$/kg (mediana)", ascending=False)
            fig_desglose = px.pie(
                df_desglose, names="Grupo", values="$/kg (mediana)",
                title="Composición del costo por grupo alimenticio",
                color_discrete_sequence=px.colors.qualitative.Pastel,
            )
            st.plotly_chart(fig_desglose, width="stretch")

    # Tabla salario histórico
    with st.expander("📋 Tabla: Salario mínimo histórico"):
        st.dataframe(
            df_salario.style.format({
                "salario_minimo": "${:,.0f}", "auxilio_transporte": "${:,.0f}",
                "total_con_auxilio": "${:,.0f}", "salario_diario": "${:,.0f}",
                "presupuesto_alimentacion_mensual": "${:,.0f}",
            }),
            width="stretch",
        )


# ──────────────────────────────────────────────
# SECCIÓN: Plan Nutricional
# ──────────────────────────────────────────────
elif seccion == "🥗 Plan Nutricional":
    st.title("🥗 Plan de Opciones para Suplir Necesidades Nutricionales")
    st.info(
        "Este plan fue diseñado considerando los precios reales de Corabastos, "
        "el salario mínimo vigente, y las recomendaciones de la OMS y nutricionistas "
        "(Dr. Rosero, Dr. Carlos Jaramillo) para combatir la malnutrición en menores de 5 años."
    )

    if plan:
        # KPIs del plan
        st.subheader("📊 Situación Actual")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Salario mínimo + aux.",
                   f"${plan['salario_actual']['total_con_auxilio']:,.0f}")
        c2.metric("Canasta familiar/mes",
                   f"${plan['costo_canasta_familia_mensual']:,.0f}")
        c3.metric("Canasta niño/mes",
                   f"${plan['costo_canasta_nino_mensual']:,.0f}")
        c4.metric("% salario en alimentos",
                   f"{plan['pct_salario_en_alimentacion']}%")

        st.divider()

        # Estrategias de ahorro
        st.subheader("🎯 Estrategias para Reducir Costos Alimentarios")
        st.caption("Opciones prácticas y realizables para que familias de salario mínimo "
                   "puedan acceder a una alimentación adecuada para sus hijos menores de 5 años.")
        for est in plan["estrategias"]:
            with st.expander(f"💡 {est['nombre']} (ahorro estimado: {est['ahorro_estimado']})"):
                st.write(est["detalle"])

        st.divider()

        # Alimentos clave contra la desnutrición
        st.subheader("🥕 Alimentos Clave para Combatir la Malnutrición")
        st.caption("Agrupados según el nutriente principal que aportan y su rol en el combate "
                   "a los diferentes tipos de malnutrición identificados en Bogotá.")
        tabs = st.tabs(list(plan["alimentos_antidesnutricion"].keys()))
        for tab, (nutriente, alimentos) in zip(tabs, plan["alimentos_antidesnutricion"].items()):
            with tab:
                for alim in alimentos:
                    st.write(f"• {alim}")

        st.divider()

        # Plan económico - productos más baratos por grupo
        st.subheader("🏷️ Opciones Más Económicas por Grupo Alimenticio")
        st.caption("Para cada grupo de la canasta, se muestran los 3 productos más baratos "
                   "disponibles en Corabastos en el último boletín analizado.")
        if plan.get("plan_economico"):
            for grupo, productos in plan["plan_economico"].items():
                with st.expander(f"🛒 {grupo}"):
                    for p in productos:
                        st.write(f"• **{p['producto']}** → ${p['valor_kilo']:,.0f}/kg")

        st.divider()

        # Costo semanal de la canasta del niño
        st.subheader("📋 Canasta Semanal Recomendada para Niño (1-5 años)")
        st.caption("Distribución semanal basada en requerimientos OMS/FAO para menores de 5 años.")
        canasta_items = []
        for grupo, info in CANASTA_BASICA_NINO.items():
            canasta_items.append({
                "Grupo": grupo,
                "kg/semana": info["kg_semanal"],
                "Productos sugeridos": ", ".join(info["productos"][:3]),
            })
        st.dataframe(pd.DataFrame(canasta_items), width="stretch", hide_index=True)

        # Visualización: brecha alimentaria
        st.subheader("📊 Brecha Alimentaria: Costo Real vs. Presupuesto Disponible")
        st.caption("Compara el costo real de la canasta con el presupuesto que una familia "
                   "de salario mínimo puede destinar a alimentación (45% del ingreso).")
        presupuesto = plan["salario_actual"]["total_con_auxilio"] * 0.45
        costo = plan["costo_canasta_familia_mensual"]
        brecha = costo - presupuesto

        fig_brecha = go.Figure()
        fig_brecha.add_trace(go.Bar(
            x=["Presupuesto disponible", "Costo canasta", "Brecha"],
            y=[presupuesto, costo, abs(brecha)],
            marker_color=[COLOR_BUENO, COLOR_NEUTRO, COLOR_MALO if brecha > 0 else COLOR_BUENO],
            text=[f"${presupuesto:,.0f}", f"${costo:,.0f}",
                  f"{'Déficit' if brecha > 0 else 'Superávit'}: ${abs(brecha):,.0f}"],
            textposition="outside",
        ))
        fig_brecha.update_layout(
            title="Presupuesto alimentario vs. costo real de canasta básica",
            yaxis_title="Pesos ($)",
            showlegend=False,
        )
        st.plotly_chart(fig_brecha, width="stretch")

        if brecha > 0:
            st.error(f"⚠️ **Déficit de ${brecha:,.0f}/mes.** Una familia con salario mínimo NO alcanza "
                     f"a cubrir la canasta básica nutricional solo con el presupuesto alimentario estimado.")
        else:
            st.success(f"✅ **Superávit de ${abs(brecha):,.0f}/mes.** La canasta básica es cubierta con el presupuesto.")


# ──────────────────────────────────────────────
# SECCIÓN: 10 Mandamientos
# ──────────────────────────────────────────────
elif seccion == "📜 10 Mandamientos":
    st.title("📜 Los 10 Mandamientos del Análisis de Datos")
    st.info(
        "Verificación del cumplimiento de las 10 buenas prácticas fundamentales "
        "del análisis de datos en nuestro proyecto. Cada mandamiento se documenta "
        "con evidencia concreta de cómo fue aplicado."
    )

    mandamientos = verificar_10_mandamientos(df_precios, df_salario, df_raw)

    for m in mandamientos:
        with st.expander(f"{m['cumplimiento']} Mandamiento #{m['numero']}: {m['mandamiento']}"):
            st.write(m["detalle"])

    st.divider()
    st.subheader("📊 Resumen de Cumplimiento")
    cumplidos = sum(1 for m in mandamientos if "✅" in m["cumplimiento"])
    fig_cumpl = go.Figure(go.Indicator(
        mode="gauge+number",
        value=cumplidos,
        domain={"x": [0, 1], "y": [0, 1]},
        title={"text": "Mandamientos Cumplidos"},
        gauge={
            "axis": {"range": [0, 10]},
            "bar": {"color": COLOR_BUENO},
            "steps": [
                {"range": [0, 6], "color": "#ffcccc"},
                {"range": [6, 8], "color": "#fff3cd"},
                {"range": [8, 10], "color": "#d4edda"},
            ],
        },
    ))
    st.plotly_chart(fig_cumpl, width="stretch")

    # Pregunta SMART del proyecto
    st.subheader("🎯 Pregunta SMART del Proyecto")
    st.success(
        "**¿En qué localidades de Bogotá se concentra la mayor prevalencia de malnutrición "
        "(desnutrición aguda, desnutrición crónica y sobrepeso/obesidad) en niños menores de 5 años "
        "durante el periodo 2020–2025, y cómo se relaciona con variables sociodemográficas como edad, "
        "sexo, estrato y acceso a servicios de salud, con el fin de priorizar intervenciones sociales focalizadas?**"
    )

    # Fuentes de datos
    st.subheader("📚 Fuentes de Datos Utilizadas")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        **📊 Datos primarios:**
        - Base de datos Observatorio de Salud de Bogotá (malnutrición)
        - 11 Boletines de Precios de Corabastos (Oct 2024 - Feb 2026)
        - Histórico de Salario Mínimo (2015-2026)
        """)
    with col2:
        st.markdown("""
        **👥 Stakeholders identificados:**
        - Padres de familia
        - Jardines infantiles públicos/privados
        - Bienestar Familiar (ICBF)
        - Fundaciones y bancos de alimentos
        - Nutricionistas (Dr. Rosero, Dr. Carlos Jaramillo)
        """)


# ──────────────────────────────────────────────
# SECCIÓN: Datos Crudos
# ──────────────────────────────────────────────
elif seccion == "📋 Datos Crudos":
    st.title("📋 Exploración de Datos")
    st.info(
        "Aquí puedes explorar directamente los datos utilizados en el análisis. "
        "La pestaña 'Dataset filtrado' muestra los datos según los filtros activos en la barra lateral. "
        "'Estadísticas' presenta un resumen numérico del dataset. "
        "En 'Descargar' puedes exportar los datos en formato CSV para analizarlos en Excel u otra herramienta."
    )
    st.divider()

    tab1, tab2, tab3 = st.tabs(["📊 Dataset filtrado", "📈 Estadísticas", "📥 Descargar"])

    with tab1:
        st.subheader(f"Datos filtrados: {len(df_filtrado)} registros")
        st.dataframe(df_filtrado, width="stretch", height=600)

    with tab2:
        st.subheader("Estadísticas descriptivas")
        cols_stats = [c for c in df_filtrado.columns if c.startswith("prop_") or c == "total_poblacion"]
        st.dataframe(df_filtrado[cols_stats].describe().round(2), width="stretch")

        st.subheader("Valores nulos por columna")
        nulos = df_filtrado.isnull().sum()
        nulos = nulos[nulos > 0]
        if len(nulos) > 0:
            st.dataframe(nulos.to_frame("Nulos"), width="stretch")
        else:
            st.success("✅ No hay valores nulos en los datos filtrados")

    with tab3:
        st.subheader("Descargar datos")
        csv = df_filtrado.to_csv(index=False, sep=";", decimal=",")
        st.download_button(
            "📥 Descargar CSV filtrado",
            csv, "malnutricion_filtrado.csv",
            "text/csv",
        )
        csv_full = df.to_csv(index=False, sep=";", decimal=",")
        st.download_button(
            "📥 Descargar CSV completo (limpio)",
            csv_full, "malnutricion_limpio_completo.csv",
            "text/csv",
        )
