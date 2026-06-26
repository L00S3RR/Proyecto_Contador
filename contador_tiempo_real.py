import serial
import numpy as np
import joblib
import time
from collections import deque
from csi_utils import parsear_csi, extraer_amplitud, aplicar_filtros, extraer_features
from config import PUERTO_ESP32, BAUD_RATE, TAM_VENTANA, RUTA_MODELO, RUTA_SCALER, HISTORIAL_SUAVIDAD

def main():
    print("=== Contador de Personas en Tiempo Real ===")
    print("Cargando modelo...")

    modelo = joblib.load(RUTA_MODELO)
    scaler = joblib.load(RUTA_SCALER)
    inverso_mapeo = joblib.load("D:/proyecto_contador/modelo/inverso_mapeo.pkl")

    BUFFER = deque(maxlen=TAM_VENTANA)
    HISTORIAL = deque(maxlen=HISTORIAL_SUAVIDAD)

    print("Conectando al ESP32...")
    ser = serial.Serial(PUERTO_ESP32, BAUD_RATE, timeout=1)
    print("Conectado. Iniciando conteo...\n")
    print("-" * 40)

    try:
        while True:
            linea = ser.readline().decode('utf-8', errors='ignore').strip()

            if 'CSI_DATA' not in linea:
                continue

            csi_vals = parsear_csi(linea)
            if csi_vals is None:
                continue

            amp = extraer_amplitud(csi_vals)
            if amp is None:
                continue

            BUFFER.append(amp)

            if len(BUFFER) == TAM_VENTANA:
                amplitudes_array = np.array(list(BUFFER))
                amplitudes_array = aplicar_filtros(amplitudes_array)

                features = extraer_features(amplitudes_array)
                features = np.array(features).reshape(1, -1)
                features = np.nan_to_num(features, nan=0.0, posinf=0.0, neginf=0.0)
                features_scaled = scaler.transform(features)

                prediccion_mapeada = modelo.predict(features_scaled)[0]
                prediccion = inverso_mapeo[prediccion_mapeada]
                probabilidad = np.max(modelo.predict_proba(features_scaled))

                HISTORIAL.append(prediccion)
                prediccion_suavizada = int(np.round(np.mean(HISTORIAL)))

                timestamp = time.strftime("%H:%M:%S")
                print(f"[{timestamp}] Personas detectadas: {prediccion_suavizada} "
                      f"(confianza: {probabilidad*100:.1f}%)")

    except KeyboardInterrupt:
        print("\nSistema detenido")
        ser.close()

if __name__ == "__main__":
    main()
