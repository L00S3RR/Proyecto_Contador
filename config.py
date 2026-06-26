import os

BASE_DIR = "D:/proyecto_contador"

PUERTO_ESP32 = "COM3"
BAUD_RATE = 115200

TAM_VENTANA = 200
OVERLAP = 100

HAMPEL_VENTANA = 5
HAMPEL_UMBRAL = 3
SAVGOL_VENTANA = 11
SAVGOL_ORDEN = 3

CARPETA_DATOS = os.path.join(BASE_DIR, "datos")
RUTA_MODELO = os.path.join(BASE_DIR, "modelo", "modelo_xgboost.pkl")
RUTA_SCALER = os.path.join(BASE_DIR, "modelo", "scaler.pkl")
RUTA_FEATURES = os.path.join(BASE_DIR, "features.npy")
RUTA_LABELS = os.path.join(BASE_DIR, "labels.npy")

EC2_URL = "http://3.23.127.10:5000"

HISTORIAL_SUAVIDAD = 5
