import serial
import csv
import time
import os
from collections import deque
import numpy as np
import matplotlib.pyplot as plt
from csi_utils import parsear_csi, extraer_amplitud
from config import PUERTO_ESP32, BAUD_RATE, CARPETA_DATOS, TAM_VENTANA

plt.ion()
fig, ax = plt.subplots(figsize=(10, 4))
fig.canvas.manager.set_window_title("CSI Heatmap - Recoleccion")
heatmap_buffer = deque(maxlen=100)
ultima_actualizacion = 0
INTERVALO_GRAFICA = 0.2


def actualizar_heatmap():
    global ultima_actualizacion
    ahora = time.time()
    if ahora - ultima_actualizacion < INTERVALO_GRAFICA:
        return
    if len(heatmap_buffer) < 2:
        return
    ultima_actualizacion = ahora

    data = np.array(heatmap_buffer).T
    ax.clear()
    im = ax.imshow(data, aspect='auto', cmap='viridis', interpolation='nearest')
    ax.set_xlabel("Paquetes")
    ax.set_ylabel("Subportadora")
    ax.set_title(f"CSI Amplitudes en Vivo ({len(heatmap_buffer)} paquetes)")
    fig.canvas.flush_events()


def recolectar(puerto, personas, duracion, carpeta=CARPETA_DATOS):
    os.makedirs(carpeta, exist_ok=True)
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    archivo = f"{carpeta}/csi_{personas}personas_{timestamp}.csv"

    print(f"\nRecolectando datos para {personas} personas durante {duracion} segundos...")
    print(f"Guardando en: {archivo}")
    print("Presiona Ctrl+C para detener antes de tiempo\n")

    ser = serial.Serial(puerto, BAUD_RATE, timeout=1)
    tiempo_inicio = time.time()
    conteo = 0

    with open(archivo, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['personas', 'raw_data'])

        try:
            while time.time() - tiempo_inicio < duracion:
                linea = ser.readline().decode('utf-8', errors='ignore').strip()
                if 'CSI_DATA' in linea:
                    writer.writerow([personas, linea])
                    conteo += 1

                    csi_vals = parsear_csi(linea)
                    if csi_vals is not None:
                        amp = extraer_amplitud(csi_vals)
                        if amp is not None:
                            heatmap_buffer.append(amp)

                    actualizar_heatmap()

                    if conteo % 100 == 0:
                        elapsed = time.time() - tiempo_inicio
                        print(f"  {conteo} muestras | {elapsed:.1f}s transcurridos")
        except KeyboardInterrupt:
            print("\nDetenido manualmente")

    ser.close()
    plt.ioff()
    plt.close(fig)
    print(f"\nRecoleccion completada: {conteo} muestras guardadas")
    return archivo


if __name__ == "__main__":
    print("=== Sistema de Recoleccion de Datos CSI ===")
    print(f"Puerto: {PUERTO_ESP32}")

    personas = int(input("\nNumero de personas en el laboratorio: "))
    duracion = int(input("Duracion de la sesion en segundos (recomendado 120): "))

    archivo = recolectar(puerto=PUERTO_ESP32, personas=personas, duracion=duracion)
    print(f"\nArchivo creado: {archivo}")
