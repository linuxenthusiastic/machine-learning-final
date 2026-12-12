import time
import json
import random
import pandas as pd
from datetime import datetime

# Cargar muestra real para mantener la distribución original
df_muestra = pd.read_csv("muestra_test.csv")
ARCHIVO_COLA = "flujo_archivos.jsonl"
INTERVALO_SEGUNDOS = 5

print(f"🚀 Iniciando Generador de Archivos PE (envío cada {INTERVALO_SEGUNDOS}s)...")
print("Presiona Ctrl + C para detener.\n")

contador = 0
while True:
    contador += 1
    # Seleccionar una fila al azar del dataset de prueba
    fila = df_muestra.sample(1).iloc[0].to_dict()
    
    # Añadir una pequeña variación realista (+/- 2%) a variables continuas
    fila["filesize"] = max(512, int(fila["filesize"] * random.uniform(0.98, 1.02)))
    fila["E_file"] = round(min(8.0, max(0.0, fila["E_file"] + random.uniform(-0.05, 0.05))), 4)
    
    # Cada 6 registros, simular un dato faltante (null) para probar robustez del Pipeline
    es_anomalo = False
    if contador % 6 == 0:
        fila["E_text"] = None
        es_anomalo = True

    registro = {
        "id_evento": contador,
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "nombre_archivo": f"setup_pkg_{random.randint(1000, 9999)}.exe",
        "anomalo": es_anomalo,
        "features": fila
    }

    # Escribir el registro al final del archivo compartido
    with open(ARCHIVO_COLA, "a", encoding="utf-8") as f:
        f.write(json.dumps(registro) + "\n")

    estado_txt = "⚠️ (con dato faltante)" if es_anomalo else "✅ (normal)"
    print(f"[{registro['timestamp']}] Enviado #{contador}: {registro['nombre_archivo']} {estado_txt}")
    
    time.sleep(INTERVALO_SEGUNDOS)
