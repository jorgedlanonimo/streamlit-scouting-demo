# ⚽ Scouting de jugadores · demo de Streamlit

App de ejemplo para la asignatura **Herramientas de programación e IA en el deporte** (UEM 2026-27).
Usa datos sintéticos, así que no necesita ningún fichero externo.

## Ejecutar en local

```bash
pip install -r requirements.txt
streamlit run app.py
```

Se abre en `http://localhost:8501`.

## Desplegar en Streamlit Community Cloud

1. Entra en [share.streamlit.io](https://share.streamlit.io) con tu cuenta de GitHub.
2. **Create app → Deploy a public app from GitHub**.
3. Repositorio: este repo · Rama: `main` · Fichero principal: `app.py`.
4. **Deploy**. En un par de minutos tienes una URL pública.

## Qué se ve en el código

| Concepto | Dónde |
|---|---|
| `st.set_page_config` | Configuración de la página |
| `@st.cache_data` | No regenerar los datos en cada interacción |
| `st.sidebar`, `multiselect`, `slider`, `number_input` | Filtros |
| `st.metric`, `st.columns` | KPIs |
| `st.tabs` | Organizar contenido |
| `st.dataframe`, `st.download_button` | Tabla y descarga CSV |
| `st.bar_chart`, `st.scatter_chart` | Gráficos nativos |
| `st.progress`, `st.stop` | Percentiles y cortar la ejecución |

> Idea clave: Streamlit **re-ejecuta el script entero** cada vez que tocas un widget.
