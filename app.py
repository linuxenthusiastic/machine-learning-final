import os
import json
import time
import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Monitor de Malware en Tiempo Real", page_icon="🛡️", layout="wide")

ARCHIVO_COLA = "flujo_archivos.jsonl"
FEATURES = ['filesize', 'E_file', 'E_text', 'SizeOfCode', 'NumberOfSections', 'CheckSum', 'has_packer']

# Cargar el pipeline entrenado UNA sola vez (en caché)
@st.cache_resource
def cargar_modelo():
    return joblib.load("modelo_malware.joblib")

modelo = cargar_modelo()

st.title("🛡️ Detector de Malware en Tiempo Real (Ejecutables PE)")
st.caption("Modelo en producción: Random Forest (Bagging) | Pipeline con Imputación + StandardScaler")

# Botón para limpiar historial antes de empezar la demo en vivo
if st.sidebar.button("🗑️ Limpiar historial"):
    if os.path.exists(ARCHIVO_COLA):
        os.remove(ARCHIVO_COLA)
    st.rerun()

# Leer registros enviados por el generador
registros = []
if os.path.exists(ARCHIVO_COLA):
    with open(ARCHIVO_COLA, "r", encoding="utf-8") as f:
        for linea in f:
            try:
                registros.append(json.loads(linea))
            except json.JSONDecodeError:
                continue

if not registros:
    st.info("⏳ Esperando archivos del generador... Ejecuta `python generador.py` en otra terminal.")
else:
    # Procesar todos los registros y generar predicciones
    historial = []
    for r in registros:
        try:
            df_in = pd.DataFrame([r["features"]])[FEATURES]
            t0 = time.perf_counter()
            pred = int(modelo.predict(df_in)[0])
            prob_malware = float(modelo.predict_proba(df_in)[0][1]) * 100
            latencia_ms = (time.perf_counter() - t0) * 1000

            historial.append({
                "Hora": r["timestamp"],
                "Archivo": r["nombre_archivo"],
                "Predicción": "🚨 MALWARE" if pred == 1 else "✅ BENIGNO",
                "Prob. Malware (%)": round(prob_malware, 2),
                "Entropía (E_file)": r["features"]["E_file"],
                "Packer": "Sí" if r["features"]["has_packer"] == 1 else "No",
                "Dato Faltante": "Sí (Imputado)" if r.get("anomalo") else "No",
                "Latencia (ms)": round(latencia_ms, 2)
            })
        except Exception as e:
            st.warning(f"Error procesando registro #{r.get('id_evento')}: {e}")

    df_hist = pd.DataFrame(historial)
    ultimo = df_hist.iloc[-1]

    # --- SECCIÓN 1: ÚLTIMA PREDICCIÓN EN VIVO ---
    st.subheader("📡 Último archivo analizado")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Archivo", ultimo["Archivo"])
    c2.metric("Diagnóstico", ultimo["Predicción"])
    c3.metric("Probabilidad Malware", f"{ultimo['Prob. Malware (%)']}%")
    c4.metric("Latencia de Inferencia", f"{ultimo['Latencia (ms)']} ms")

    if "MALWARE" in ultimo["Predicción"]:
        st.error(f"ALERTA DE SEGURIDAD: `{ultimo['Archivo']}` bloqueado automáticamente a las {ultimo['Hora']}.")
    else:
        st.success(f"ARCHIVO SEGURO: `{ultimo['Archivo']}` verificado a las {ultimo['Hora']}.")

    # --- SECCIÓN 2: MÉTRICAS Y GRÁFICO EN VIVO ---
    st.divider()
    col_izq, col_der = st.columns([2, 1])

    with col_izq:
        st.subheader("📋 Historial de predicciones (más reciente arriba)")
        st.dataframe(df_hist.iloc[::-1], use_container_width=True, height=300)

    with col_der:
        st.subheader("📊 Evolución de Riesgo (%)")
        st.line_chart(df_hist["Prob. Malware (%)"])
        total_mal = (df_hist["Predicción"] == "🚨 MALWARE").sum()
        st.write(f"**Total analizados:** {len(df_hist)} | **Malwares bloqueados:** {total_mal}")

# Auto-actualización cada 5 segundos
time.sleep(5)
st.rerun()
