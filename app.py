"""
App de ejemplo con Streamlit: Scouting de jugadores
Herramientas de programación e IA en el deporte · UEM 2026-27

Cómo ejecutarla en local:
    pip install -r requirements.txt
    streamlit run app.py

Idea clave: Streamlit vuelve a ejecutar ESTE SCRIPT ENTERO de arriba abajo
cada vez que el usuario toca un widget (slider, selectbox...).
"""

import numpy as np
import pandas as pd
import streamlit as st

# ---------------------------------------------------------------------------
# 1. Configuración de la página (siempre lo primero)
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Scouting UEM", page_icon="⚽", layout="wide")

st.title("⚽ Scouting de jugadores")
st.caption("App de ejemplo para la clase · datos sintéticos generados con NumPy")


# ---------------------------------------------------------------------------
# 2. Datos
#    @st.cache_data guarda el resultado: aunque el script se re-ejecute,
#    los datos NO se vuelven a generar (en un caso real: leer un CSV o una API)
# ---------------------------------------------------------------------------
@st.cache_data
def cargar_datos(n: int = 300, semilla: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(semilla)
    posiciones = rng.choice(
        ["Portero", "Defensa", "Centrocampista", "Delantero"],
        size=n,
        p=[0.1, 0.35, 0.35, 0.2],
    )
    # Cada posición tiene un perfil distinto de goles esperados por partido
    media_goles = {"Portero": 0.0, "Defensa": 0.05, "Centrocampista": 0.15, "Delantero": 0.45}

    df = pd.DataFrame(
        {
            "jugador": [f"Jugador {i:03d}" for i in range(n)],
            "posicion": posiciones,
            "edad": rng.integers(17, 37, size=n),
            "minutos": rng.integers(200, 3400, size=n),
            "km_por_partido": rng.normal(10, 1.2, size=n).round(1),
            "sprints_por_partido": rng.poisson(25, size=n),
            "pases_completados_pct": rng.normal(80, 6, size=n).clip(50, 97).round(1),
        }
    )
    partidos = df["minutos"] / 90
    df["goles"] = rng.poisson(partidos * df["posicion"].map(media_goles))
    df["asistencias"] = rng.poisson(partidos * 0.08)
    # Valor de mercado inventado: depende de edad, goles y minutos (+ ruido)
    df["valor_mercado_M"] = (
        30 - (df["edad"] - 25).abs() * 1.2 + df["goles"] * 0.8 + df["minutos"] / 400
        + rng.normal(0, 3, size=n)
    ).clip(0.5).round(1)
    return df


df = cargar_datos()

# ---------------------------------------------------------------------------
# 3. Barra lateral con filtros (widgets)
#    Cada widget DEVUELVE su valor actual -> lo usamos como una variable normal
# ---------------------------------------------------------------------------
st.sidebar.header("🔎 Filtros")

posiciones_sel = st.sidebar.multiselect(
    "Posición",
    options=sorted(df["posicion"].unique()),
    default=["Centrocampista", "Delantero"],
)
edad_min, edad_max = st.sidebar.slider("Edad", 17, 36, (18, 30))
minutos_min = st.sidebar.number_input("Minutos mínimos jugados", 0, 3400, 900, step=100)

filtrado = df[
    df["posicion"].isin(posiciones_sel)
    & df["edad"].between(edad_min, edad_max)
    & (df["minutos"] >= minutos_min)
]

if filtrado.empty:
    st.warning("Ningún jugador cumple los filtros. Prueba a relajarlos 😉")
    st.stop()  # corta la ejecución aquí

# ---------------------------------------------------------------------------
# 4. KPIs con st.metric
# ---------------------------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Jugadores", len(filtrado))
c2.metric("Edad media", f"{filtrado['edad'].mean():.1f}")
c3.metric("Goles totales", int(filtrado["goles"].sum()))
c4.metric(
    "Valor medio (M€)",
    f"{filtrado['valor_mercado_M'].mean():.1f}",
    delta=f"{filtrado['valor_mercado_M'].mean() - df['valor_mercado_M'].mean():+.1f} vs total",
)

# ---------------------------------------------------------------------------
# 5. Pestañas: organizar el contenido
# ---------------------------------------------------------------------------
tab_tabla, tab_graficos, tab_jugador = st.tabs(["📋 Tabla", "📊 Gráficos", "👤 Ficha de jugador"])

with tab_tabla:
    st.subheader("Jugadores filtrados")
    orden = st.selectbox(
        "Ordenar por",
        ["valor_mercado_M", "goles", "asistencias", "minutos", "km_por_partido"],
    )
    st.dataframe(
        filtrado.sort_values(orden, ascending=False),
        use_container_width=True,
        hide_index=True,
    )
    # Descargar los datos filtrados como CSV
    st.download_button(
        "⬇️ Descargar CSV",
        filtrado.to_csv(index=False).encode("utf-8"),
        file_name="scouting_filtrado.csv",
        mime="text/csv",
    )

with tab_graficos:
    izq, der = st.columns(2)
    with izq:
        st.subheader("Goles por posición")
        st.bar_chart(filtrado.groupby("posicion")["goles"].sum())
    with der:
        st.subheader("Edad vs valor de mercado")
        st.scatter_chart(filtrado, x="edad", y="valor_mercado_M", color="posicion")

    st.subheader("Distribución de km por partido")
    hist = (
        pd.cut(filtrado["km_por_partido"], bins=10)
        .value_counts()
        .sort_index()
    )
    hist.index = hist.index.astype(str)
    st.bar_chart(hist)

with tab_jugador:
    nombre = st.selectbox("Elige un jugador", filtrado["jugador"])
    j = filtrado.set_index("jugador").loc[nombre]

    st.markdown(f"### {nombre} · {j['posicion']} · {j['edad']} años")
    a, b, c = st.columns(3)
    a.metric("Goles", int(j["goles"]))
    b.metric("Asistencias", int(j["asistencias"]))
    c.metric("Valor (M€)", j["valor_mercado_M"])

    # Comparar con la media de su posición (percentil)
    misma_pos = df[df["posicion"] == j["posicion"]]
    st.markdown("**Percentil frente a jugadores de su misma posición**")
    for col in ["km_por_partido", "sprints_por_partido", "pases_completados_pct"]:
        pct = (misma_pos[col] < j[col]).mean()
        st.progress(float(pct), text=f"{col}: {j[col]} → percentil {pct:.0%}")

st.divider()
st.caption("Hecho con Streamlit · Herramientas de programación e IA en el deporte · UEM")
