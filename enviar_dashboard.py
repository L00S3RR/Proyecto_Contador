import serial
import numpy as np
import joblib
import socketio
import time
from collections import deque
from csi_utils import parsear_csi, extraer_amplitud, aplicar_filtros, extraer_features
from config import PUERTO_ESP32, BAUD_RATE, TAM_VENTANA, RUTA_MODELO, RUTA_SCALER, EC2_URL, HISTORIAL_SUAVIDAD

sio = socketio.Client()

def main():
    print("=== Enviando datos al Dashboard ===")
    print(f"Conectando a {EC2_URL}...")

    try:
        sio.connect(EC2_URL)
        print("Conectado al servidor EC2")
    except Exception as e:
        print(f"Error conectando al EC2: {e}")
        return

    print("Cargando modelo...")
    modelo = joblib.load(RUTA_MODELO)
    scaler = joblib.load(RUTA_SCALER)
    inverso_mapeo = joblib.load("D:/proyecto_contador/modelo/inverso_mapeo.pkl")

    BUFFER = deque(maxlen=TAM_VENTANA)
    HISTORIAL_PRED = deque(maxlen=HISTORIAL_SUAVIDAD)

    print(f"Conectando al ESP32 en {PUERTO_ESP32}...")
    ser = serial.Serial(PUERTO_ESP32, BAUD_RATE, timeout=1)
    print("Sistema completo funcionando. Enviando datos al dashboard...\n")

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

                prediccion_mapeada = int(modelo.predict(features_scaled)[0])
                prediccion = inverso_mapeo[prediccion_mapeada]
                probabilidad = float(np.max(modelo.predict_proba(features_scaled))) * 100

                HISTORIAL_PRED.append(prediccion)
                prediccion_suavizada = int(np.round(np.mean(HISTORIAL_PRED)))

                csi_amplitudes = list(BUFFER)[-1]

                datos = {
                    'personas': prediccion_suavizada,
                    'confianza': round(probabilidad, 1),
                    'csi_data': [round(x, 2) for x in csi_amplitudes],
                    'esp32_conectado': True
                }

                sio.emit('actualizar_datos', datos)
                print(f"Enviado -> Personas: {prediccion_suavizada} | Confianza: {probabilidad:.1f}%")

    except KeyboardInterrupt:
        print("\nDetenido")
        datos_desconectado = {
            'personas': 0,
            'confianza': 0,
            'csi_data': [],
            'esp32_conectado': False
        }
        sio.emit('actualizar_datos', datos_desconectado)
        ser.close()
        sio.disconnect()

if __name__ == "__main__":
    main()
