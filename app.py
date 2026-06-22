import streamlit as st
import requests
from bs4 import BeautifulSoup
import pandas as pd
import matplotlib.pyplot as plt
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
import io

# -------- CONFIG --------
st.set_page_config(page_title="Evaluador de Recursos Digitales", layout="centered")

st.title("📊 Evaluador de Materiales Didácticos Digitales")
st.subheader("Modo investigación (basado en Manuel Area)")

url = st.text_input("🔗 Pegá la URL del recurso:")

# -------- FUNCIONES --------

def extraer_contenido(url):
    try:
        r = requests.get(url, timeout=10)
        html = r.text
        soup = BeautifulSoup(html, "html.parser")
        texto = soup.get_text()
        return texto[:3000], html
    except:
        return "", ""

def evaluar_contenido(texto, html):

    puntajes = {}

    # Interactividad
    interacciones = html.count("<input") + html.count("<button")
    puntajes["Interactividad"] = min(5, interacciones)

    # Navegación
    enlaces = html.count("<a ")
    puntajes["Navegación"] = 5 if enlaces > 10 else 3

    # Diseño
    longitud = len(texto)
    puntajes["Diseño"] = 5 if 500 < longitud < 3000 else 3

    # Multimedialidad
    imagenes = html.count("<img")
    videos = html.count("<video") + html.count("iframe")
    puntajes["Multimedialidad"] = min(5, imagenes + videos)

    # Actividad cognitiva
    if "analizar" in texto or "resolver" in texto:
        puntajes["Actividad cognitiva"] = 5
    elif "responder" in texto or "seleccionar" in texto:
        puntajes["Actividad cognitiva"] = 3
    else:
        puntajes["Actividad cognitiva"] = 2

    # Retroalimentación
    if "correcto" in texto or "incorrecto" in texto:
        puntajes["Retroalimentación"] = 4
    else:
        puntajes["Retroalimentación"] = 2

    return puntajes

def generar_informe(resultados, promedio):

    nivel = "alto" if promedio >= 4 else "medio" if promedio >= 3 else "bajo"

    return f"""
El recurso fue evaluado mediante una rúbrica basada en criterios de tecnología educativa.

El puntaje global obtenido es {round(promedio,2)}, lo que lo ubica en un nivel {nivel}.

Se observa que la interactividad alcanza {resultados['Interactividad']}, mientras que la actividad cognitiva se ubica en {resultados['Actividad cognitiva']}.

Se recomienda fortalecer la retroalimentación y promover tareas de mayor complejidad cognitiva.
"""

def generar_pdf(informe):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer)
    styles = getSampleStyleSheet()

    contenido = [Paragraph(informe, styles["Normal"])]

    doc.build(contenido)
    buffer.seek(0)

    return buffer

# -------- EJECUCIÓN --------

if st.button("Evaluar"):

    if url:

        with st.spinner("Analizando recurso..."):

            texto, html = extraer_contenido(url)
            resultados = evaluar_contenido(texto, html)

            df = pd.DataFrame(list(resultados.items()), columns=["Dimensión", "Puntaje"])

            st.success("Evaluación completa ✅")

            # TABLA
            st.subheader("📋 Resultados")
            st.dataframe(df)

            # PROMEDIO
            promedio = sum(resultados.values()) / len(resultados)
            st.metric("📊 Puntaje global", round(promedio, 2))

            # NIVEL
            if promedio >= 4:
                nivel = "Alto"
            elif promedio >= 3:
                nivel = "Medio"
            else:
                nivel = "Bajo"

            st.write(f"Nivel de calidad: **{nivel}**")

            # EXCEL
            excel = df.to_csv(index=False).encode('utf-8')
            st.download_button("📊 Descargar Excel", excel, "resultados.csv")

            # GRÁFICO
            st.subheader("📈 Visualización")
            fig, ax = plt.subplots()
            ax.bar(df["Dimensión"], df["Puntaje"])
            ax.set_ylim(0, 5)
            plt.xticks(rotation=30)
            st.pyplot(fig)

            # INFORME
            st.subheader("📝 Informe")
            informe = generar_informe(resultados, promedio)
            st.write(informe)

            # PDF
            pdf = generar_pdf(informe)
            st.download_button("📄 Descargar PDF", pdf, "evaluacion.pdf")

    else:
        st.warning("Pegá una URL primero.")