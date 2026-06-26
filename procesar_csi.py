import pandas as pd
import numpy as np
import os
import glob
from csi_utils import parsear_csi, extraer_amplitud, aplicar_filtros, extraer_features
from config import CARPETA_DATOS, TAM_VENTANA, OVERLAP, RUTA_FEATURES, RUTA_LABELS

def procesar_archivo(archivo_csv, tam_ventana=TAM_VENTANA, overlap=OVERLAP):
    print(f"Procesando: {archivo_csv}")
    df = pd.read_csv(archivo_csv)

    personas = df['personas'].iloc[0]
    amplitudes_todas = []

    for _, row in df.iterrows():
        csi_vals = parsear_csi(str(row['raw_data']))
        if csi_vals is None:
            continue
        amp = extraer_amplitud(csi_vals)
        if amp is None:
            continue
        amplitudes_todas.append(amp)

    if len(amplitudes_todas) < tam_ventana:
        print(f"  Datos insuficientes: {len(amplitudes_todas)} muestras")
        return None, None

    amplitudes_array = np.array(amplitudes_todas)

    amplitudes_array = aplicar_filtros(amplitudes_array)

    features_list = []
    labels_list = []

    inicio = 0
    while inicio + tam_ventana <= len(amplitudes_array):
        ventana = amplitudes_array[inicio:inicio + tam_ventana]
        feats = extraer_features(ventana)
        features_list.append(feats)
        labels_list.append(personas)
        inicio += (tam_ventana - overlap)

    print(f"  {len(features_list)} ventanas extraidas | Clase: {personas} personas")
    return features_list, labels_list


def procesar_todos(carpeta=CARPETA_DATOS):
    archivos = glob.glob(f"{carpeta}/csi_*.csv")

    if not archivos:
        print("No se encontraron archivos CSV en la carpeta datos/")
        return None, None

    todos_features = []
    todos_labels = []

    for archivo in archivos:
        feats, labels = procesar_archivo(archivo)
        if feats is not None:
            todos_features.extend(feats)
            todos_labels.extend(labels)

    print(f"\nTotal muestras procesadas: {len(todos_features)}")
    return np.array(todos_features), np.array(todos_labels)


if __name__ == "__main__":
    X, y = procesar_todos()

    if X is not None:
        print(f"Shape de features: {X.shape}")
        print(f"Clases encontradas: {np.unique(y)}")

        np.save(RUTA_FEATURES, X)
        np.save(RUTA_LABELS, y)
        print("\nFeatures y labels guardados correctamente")
