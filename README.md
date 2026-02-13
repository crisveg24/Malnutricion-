# Análisis de Malnutrición Infantil en Bogotá

Proyecto de análisis de datos sobre malnutrición en niños menores de 5 años en las localidades de Bogotá (2015–2025), integrando datos de salud, precios de alimentos y salario mínimo para generar un plan de opciones nutricionales.

## Pregunta SMART

> ¿En qué localidades de Bogotá se concentra la mayor prevalencia de malnutrición (desnutrición aguda, desnutrición crónica y sobrepeso/obesidad) en niños menores de 5 años durante el periodo 2020–2025, y cómo se relaciona con variables sociodemográficas, con el fin de priorizar intervenciones sociales focalizadas?

## Fuentes de datos

| Fuente | Descripción | Formato |
|--------|-------------|---------|
| Observatorio de Salud de Bogotá | Indicadores de malnutrición por localidad (242 registros, 2015–2025) | CSV |
| Boletines de Corabastos | Precios mayoristas de ~174 productos alimenticios (11 boletines, Oct 2024 – Feb 2026) | PDF |
| Histórico Salario Mínimo | Salario mínimo legal con auxilio de transporte (2015–2026) | Excel |
| Nutricionistas | Recomendaciones OMS/FAO, Dr. Rosero, Dr. Carlos Jaramillo | Referencia |

## Estructura del proyecto

```
Analisis_datos/
├── dashboard.py              # Dashboard interactivo (Streamlit)
├── limpieza_analisis.py      # Pipeline de limpieza + generación de insights
├── analisis_corabastos.py    # Extracción de PDFs + análisis de canasta
├── osb_malnutricion5agnos.csv # Dataset de malnutrición (OSB)
├── pdfs/
│   ├── MALNUTRICIÓN.pdf      # Documento del proyecto
│   ├── Bitakora-historico-salario-minimo-aux-2.xlsx
│   └── Corabastos PDF/
│       └── Corabastos PDF/   # 11 boletines de precios (.pdf)
└── README.md
```

## Requisitos

- **Python 3.10+**
- Librerías: `streamlit`, `pandas`, `plotly`, `numpy`, `pdfplumber`, `openpyxl`

## Instalación y ejecución

### 1. Clonar o descargar el proyecto

```bash
cd ruta/donde/quieras/el/proyecto
```

### 2. Crear un entorno virtual

```bash
python -m venv .venv
```

Activar:
- **Windows (PowerShell):** `.\.venv\Scripts\Activate.ps1`
- **Windows (CMD):** `.\.venv\Scripts\activate.bat`
- **Linux/Mac:** `source .venv/bin/activate`

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Ejecutar el dashboard

```bash
cd Analisis_datos
streamlit run dashboard.py
```

Se abrirá automáticamente en el navegador en `http://localhost:8501`.

## Secciones del dashboard

| Sección | Qué muestra |
|---------|------------|
| 🏠 **Resumen General** | KPIs, tendencias de Bogotá, mapa de calor por localidad |
| 🧹 **Proceso de Limpieza** | Documentación de los 8 pasos de limpieza aplicados |
| 💡 **Insights** | 8 hallazgos con visualizaciones automáticas |
| 📈 **Tendencias** | Evolución de cualquier indicador por localidad |
| 🗺️ **Comparativa Local** | Barras, radar y tabla comparativa entre localidades |
| 🛒 **Precios Corabastos** | Distribución y evolución de precios de alimentos |
| 💰 **Salario vs Canasta** | Costo de canasta básica vs. salario mínimo |
| 🥗 **Plan Nutricional** | Estrategias de ahorro, alimentos clave, brecha alimentaria |
| 📜 **10 Mandamientos** | Verificación de buenas prácticas del análisis de datos |
| 📋 **Datos Crudos** | Exploración libre y descarga de datos |

## Hallazgos principales

- La canasta básica familiar mensual cuesta **~$709,000** (precios Corabastos Feb 2026), representando **~35.5%** del salario mínimo con auxilio ($2,000,000).
- Las localidades con mayor desnutrición global son **Sumapaz**, **Santa Fe** y **Los Mártires**.
- El **exceso de peso** (sobrepeso + obesidad) supera el 3.5% en la mayoría de localidades.
- Se proponen **5 estrategias** de ahorro alimentario con potencial de reducción del 10–50% en costos.

## Los 10 Mandamientos de los Datos

El proyecto cumple con las 10 buenas prácticas de análisis de datos. La verificación completa está documentada en la sección "📜 10 Mandamientos" del dashboard.

## Autores

Proyecto académico de análisis de datos.

## Licencia

Uso académico.
