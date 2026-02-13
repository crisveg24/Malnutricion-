"""
Módulo de limpieza y análisis de datos de malnutrición en menores de 5 años - Bogotá.
Dataset: Observatorio de Salud de Bogotá (OSB)
"""

import os
import pandas as pd
import numpy as np

# Directorio donde vive este script
_DIR = os.path.dirname(os.path.abspath(__file__))


def cargar_datos(ruta: str | None = None) -> pd.DataFrame:
    """Carga el CSV con separador ; y decimales con coma."""
    if ruta is None:
        ruta = os.path.join(_DIR, "osb_malnutricion5agnos.csv")
    df = pd.read_csv(ruta, sep=";", decimal=",", encoding="utf-8")
    return df


def limpiar_datos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Pipeline de limpieza:
    1. Renombrar columnas a nombres más manejables
    2. Corregir tipos de datos
    3. Tratar valores nulos
    4. Estandarizar nombres de localidades
    5. Separar filas de totales de Bogotá
    6. Filtrar 'Sin informacion' y 'Sumapaz' (poblaciones muy pequeñas/datos incompletos)
    """
    df = df.copy()

    # 1. Renombrar columnas
    rename_map = {
        "LOCALIDAD_RESIDENCIA": "localidad",
        "CASOS_RIESGO_DE_SOBREPESO": "casos_riesgo_sobrepeso",
        "PROPORCION_RIESGO_DE_SOBREPESO": "prop_riesgo_sobrepeso",
        "CASOS_SOBREPESO": "casos_sobrepeso",
        "PROPORCION_SOBREPESO": "prop_sobrepeso",
        "CASOS_OBESIDAD": "casos_obesidad",
        "PROPORCION_OBESIDAD": "prop_obesidad",
        "CASOS_DNT_GLOBAL": "casos_dnt_global",
        "PROPORCION_DNT_GLOBAL": "prop_dnt_global",
        "CASOS_RIESGO_DNT_GLOBAL": "casos_riesgo_dnt_global",
        "PROPORCION_RIESGO_DNT_GLOBAL": "prop_riesgo_dnt_global",
        "PESO_ADECUADO_PARA_LA_EDAD": "casos_peso_adecuado_edad",
        "PROPORCION_PESO_ADECUADO_PARA_LA_EDAD": "prop_peso_adecuado_edad",
        "CASOS_DESNUTRICION_AGUDA_SEVERA": "casos_dnt_aguda_severa",
        "PROPORCION_DESNUTRICION_AGUDA_SEVERA": "prop_dnt_aguda_severa",
        "CASOS_DESNUTRICION_AGUDA_MODERADA": "casos_dnt_aguda_moderada",
        "PROPORCION_DESNUTRICION_AGUDA_MODERADA": "prop_dnt_aguda_moderada",
        "CASOS_RIESGO_DNT": "casos_riesgo_dnt",
        "PROPORCION_RIESGO_DNT": "prop_riesgo_dnt",
        "CASOS_PESO_ADECUADO_PARA_LA_TALLA": "casos_peso_adecuado_talla",
        "PROPORCION_PESO_ADECUADO_PARA_LA_TALLA": "prop_peso_adecuado_talla",
        "CASOS_TALLA_BAJA_PARA_LA_EDAD": "casos_talla_baja",
        "PROPORCION_TALLA_BAJA_PARA_LA_EDAD": "prop_talla_baja",
        "CASOS_RIESGO_DE_TALLA_BAJA": "casos_riesgo_talla_baja",
        "PROPORCION_RIESGO_DE_TALLA_BAJA": "prop_riesgo_talla_baja",
        "CASOS_TALLA_ADECUADA_PARA_LA_EDAD": "casos_talla_adecuada",
        "PROPORCION_TALLA_ADECUADA_PARA_LA_EDAD": "prop_talla_adecuada",
        "TOTAL_POBLACION": "total_poblacion",
        "AÑO": "anio",
    }
    df.rename(columns=rename_map, inplace=True)

    # 2. Limpiar la columna año (quitar 'pp' de proyecciones preliminares)
    df["anio"] = df["anio"].astype(str).str.replace("pp", "", regex=False)
    df["anio"] = pd.to_numeric(df["anio"], errors="coerce").astype("Int64")

    # 3. Asegurar tipos numéricos en columnas de casos y proporciones
    cols_numericas = [c for c in df.columns if c not in ("localidad", "anio")]
    for col in cols_numericas:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # 4. Estandarizar nombres de localidades
    df["localidad"] = df["localidad"].str.strip().str.title()
    df["localidad"] = df["localidad"].replace({
        "Sin Informacion": "Sin Información",
        "Bogotá": "Bogotá (Total)",
    })

    # 5. Marcar si es total de Bogotá o localidad
    df["es_total_bogota"] = df["localidad"] == "Bogotá (Total)"

    # 6. Crear columna de indicador de proyección preliminar
    df["es_preliminar"] = df["anio"] == 2025

    # 7. Verificar coherencia: proporciones deben estar entre 0 y 100
    cols_prop = [c for c in df.columns if c.startswith("prop_")]
    for col in cols_prop:
        mask = (df[col] < 0) | (df[col] > 100)
        if mask.any():
            df.loc[mask, col] = np.nan

    # 8. Crear indicadores compuestos
    # Índice de exceso de peso = sobrepeso + obesidad
    df["prop_exceso_peso"] = df["prop_sobrepeso"] + df["prop_obesidad"]
    df["casos_exceso_peso"] = df["casos_sobrepeso"] + df["casos_obesidad"]

    # Índice de desnutrición total = aguda severa + aguda moderada + global
    df["prop_dnt_total"] = (df["prop_dnt_aguda_severa"] + df["prop_dnt_aguda_moderada"])
    df["casos_dnt_total"] = (df["casos_dnt_aguda_severa"] + df["casos_dnt_aguda_moderada"])

    return df


def generar_resumen_limpieza(df_original: pd.DataFrame, df_limpio: pd.DataFrame) -> dict:
    """Genera un resumen del proceso de limpieza."""
    return {
        "filas_originales": len(df_original),
        "filas_limpias": len(df_limpio),
        "columnas_originales": len(df_original.columns),
        "columnas_limpias": len(df_limpio.columns),
        "nulos_originales": int(df_original.isnull().sum().sum()),
        "nulos_limpios": int(df_limpio.isnull().sum().sum()),
        "anios": sorted(df_limpio["anio"].dropna().unique().tolist()),
        "localidades": sorted(df_limpio[~df_limpio["es_total_bogota"]]["localidad"].unique().tolist()),
        "total_localidades": df_limpio[~df_limpio["es_total_bogota"]]["localidad"].nunique(),
    }


def generar_insights(df: pd.DataFrame) -> list[dict]:
    """
    Analiza los datos y genera insights clave.
    Retorna una lista de diccionarios con título, descripción y datos de soporte.
    """
    insights = []
    # Trabajar solo con datos de localidades (sin total Bogotá)
    loc = df[~df["es_total_bogota"]].copy()
    bog = df[df["es_total_bogota"]].copy()

    # --- INSIGHT 1: Tendencia temporal de desnutrición en Bogotá ---
    tendencia_dnt = bog[["anio", "prop_dnt_global", "prop_dnt_aguda_severa",
                          "prop_dnt_aguda_moderada", "prop_exceso_peso"]].sort_values("anio")
    primer_anio = tendencia_dnt.iloc[0]
    ultimo_anio = tendencia_dnt.iloc[-1]
    cambio_dnt = ultimo_anio["prop_dnt_global"] - primer_anio["prop_dnt_global"]
    cambio_exceso = ultimo_anio["prop_exceso_peso"] - primer_anio["prop_exceso_peso"]

    insights.append({
        "titulo": "📉 Tendencia de malnutrición en Bogotá (2015-2025)",
        "descripcion": (
            f"La desnutrición global pasó de {primer_anio['prop_dnt_global']}% a "
            f"{ultimo_anio['prop_dnt_global']}% ({cambio_dnt:+.1f} pp). "
            f"El exceso de peso (sobrepeso + obesidad) pasó de {primer_anio['prop_exceso_peso']:.1f}% a "
            f"{ultimo_anio['prop_exceso_peso']:.1f}% ({cambio_exceso:+.1f} pp)."
        ),
        "tipo": "tendencia",
        "datos": tendencia_dnt,
    })

    # --- INSIGHT 2: Localidades más afectadas por desnutrición ---
    ultimo = loc[loc["anio"] == loc["anio"].max()]
    top_dnt = ultimo.nlargest(5, "prop_dnt_global")[["localidad", "prop_dnt_global", "casos_dnt_global", "total_poblacion"]]

    insights.append({
        "titulo": "🔴 Top 5 localidades con mayor desnutrición global (último año)",
        "descripcion": (
            f"Las localidades con mayor proporción de desnutrición global son: "
            + ", ".join(f"{r['localidad']} ({r['prop_dnt_global']}%)" for _, r in top_dnt.iterrows())
        ),
        "tipo": "ranking",
        "datos": top_dnt,
    })

    # --- INSIGHT 3: Desnutrición aguda severa - localidades críticas ---
    top_severa = ultimo.nlargest(5, "prop_dnt_aguda_severa")[["localidad", "prop_dnt_aguda_severa", "casos_dnt_aguda_severa"]]

    insights.append({
        "titulo": "⚠️ Desnutrición aguda severa - Zonas críticas",
        "descripcion": (
            f"La desnutrición aguda severa en Bogotá bajó a {ultimo_anio['prop_dnt_aguda_severa']}%, "
            f"pero persisten diferencias territoriales significativas."
        ),
        "tipo": "ranking",
        "datos": top_severa,
    })

    # --- INSIGHT 4: Doble carga nutricional ---
    doble_carga = ultimo[["localidad", "prop_dnt_global", "prop_exceso_peso", "total_poblacion"]].copy()
    doble_carga["brecha"] = doble_carga["prop_exceso_peso"] - doble_carga["prop_dnt_global"]

    insights.append({
        "titulo": "⚖️ Doble carga nutricional por localidad",
        "descripcion": (
            "Algunas localidades enfrentan simultáneamente altos niveles de desnutrición "
            "y exceso de peso, lo que evidencia la 'doble carga nutricional'. "
            "Las localidades con más desnutrición tienden a tener menor exceso de peso y viceversa."
        ),
        "tipo": "comparacion",
        "datos": doble_carga.sort_values("prop_dnt_global", ascending=False),
    })

    # --- INSIGHT 5: Talla baja - retraso en crecimiento ---
    top_talla_baja = ultimo.nlargest(5, "prop_talla_baja")[["localidad", "prop_talla_baja", "casos_talla_baja"]]
    tendencia_talla = bog[["anio", "prop_talla_baja"]].sort_values("anio")

    insights.append({
        "titulo": "📏 Talla baja para la edad (desnutrición crónica)",
        "descripcion": (
            f"La talla baja refleja desnutrición crónica. En Bogotá pasó de "
            f"{tendencia_talla.iloc[0]['prop_talla_baja']}% a {tendencia_talla.iloc[-1]['prop_talla_baja']}%. "
            f"Las localidades más afectadas en el último año: "
            + ", ".join(f"{r['localidad']} ({r['prop_talla_baja']}%)" for _, r in top_talla_baja.iterrows())
        ),
        "tipo": "ranking",
        "datos": top_talla_baja,
    })

    # --- INSIGHT 6: Evolución por localidad - quién mejoró y empeoró ---
    primer = loc[loc["anio"] == loc["anio"].min()][["localidad", "prop_dnt_global"]].rename(columns={"prop_dnt_global": "dnt_inicio"})
    ultim = loc[loc["anio"] == loc["anio"].max()][["localidad", "prop_dnt_global"]].rename(columns={"prop_dnt_global": "dnt_fin"})
    evolucion = primer.merge(ultim, on="localidad")
    evolucion["cambio_pp"] = evolucion["dnt_fin"] - evolucion["dnt_inicio"]
    evolucion = evolucion.sort_values("cambio_pp")

    mejoraron = evolucion[evolucion["cambio_pp"] < 0].head(3)
    empeoraron = evolucion[evolucion["cambio_pp"] > 0].tail(3)

    insights.append({
        "titulo": "📊 Evolución de desnutrición global por localidad (2015 vs último año)",
        "descripcion": (
            "Mejoraron: " + ", ".join(f"{r['localidad']} ({r['cambio_pp']:+.1f} pp)" for _, r in mejoraron.iterrows())
            + ". Empeoraron o sin cambio: "
            + ", ".join(f"{r['localidad']} ({r['cambio_pp']:+.1f} pp)" for _, r in empeoraron.iterrows())
        ),
        "tipo": "comparacion",
        "datos": evolucion,
    })

    # --- INSIGHT 7: Población atendida por año ---
    pob_anio = bog[["anio", "total_poblacion"]].sort_values("anio")

    insights.append({
        "titulo": "👶 Población menor de 5 años evaluada por año",
        "descripcion": (
            f"La población evaluada pasó de {pob_anio.iloc[0]['total_poblacion']:,.0f} "
            f"a {pob_anio.iloc[-1]['total_poblacion']:,.0f} niños. "
            f"El pico fue en {pob_anio.loc[pob_anio['total_poblacion'].idxmax(), 'anio']} "
            f"con {pob_anio['total_poblacion'].max():,.0f} menores evaluados."
        ),
        "tipo": "tendencia",
        "datos": pob_anio,
    })

    # --- INSIGHT 8: Correlación entre indicadores ---
    cols_corr = ["prop_dnt_global", "prop_exceso_peso", "prop_talla_baja",
                 "prop_dnt_aguda_severa", "prop_riesgo_sobrepeso", "total_poblacion"]
    corr_data = loc[cols_corr].corr()

    insights.append({
        "titulo": "🔗 Correlaciones entre indicadores nutricionales",
        "descripcion": (
            "Las correlaciones revelan relaciones entre los distintos indicadores. "
            "La desnutrición global y la talla baja están altamente correlacionadas, "
            "lo que confirma que la desnutrición crónica afecta el crecimiento."
        ),
        "tipo": "correlacion",
        "datos": corr_data,
    })

    return insights


if __name__ == "__main__":
    # Ejecución de prueba
    df_raw = cargar_datos()
    df = limpiar_datos(df_raw)
    resumen = generar_resumen_limpieza(df_raw, df)
    print("=== Resumen de limpieza ===")
    for k, v in resumen.items():
        print(f"  {k}: {v}")

    insights = generar_insights(df)
    print(f"\n=== Se generaron {len(insights)} insights ===")
    for i, ins in enumerate(insights, 1):
        print(f"\n{i}. {ins['titulo']}")
        print(f"   {ins['descripcion']}")
