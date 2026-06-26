import numpy as np
from scipy.signal import savgol_filter

def parsear_csi(raw_line):
    try:
        inicio = raw_line.index('[') + 1
        fin = raw_line.index(']')
        valores = list(map(int, raw_line[inicio:fin].split()))
        return valores
    except:
        return None

def extraer_amplitud(csi_valores):
    if len(csi_valores) < 128:
        return None
    amplitudes = []
    for i in range(0, 128, 2):
        real = csi_valores[i]
        imag = csi_valores[i + 1]
        amplitudes.append(np.sqrt(real ** 2 + imag ** 2))
    return amplitudes

def hampel_filter(datos, ventana=5, umbral=3):
    datos = np.array(datos, dtype=float)
    resultado = datos.copy()
    k = 1.4826
    for i in range(ventana, len(datos) - ventana):
        segmento = datos[i - ventana:i + ventana + 1]
        mediana = np.median(segmento)
        mad = k * np.median(np.abs(segmento - mediana))
        if mad > 0 and np.abs(datos[i] - mediana) > umbral * mad:
            resultado[i] = mediana
    return resultado

def suavizar_savgol(datos, ventana=11, orden=3):
    if len(datos) < ventana:
        return datos
    return savgol_filter(datos, ventana, orden)

def aplicar_filtros(amplitudes_array, ventana_hampel=5, umbral_hampel=3, ventana_savgol=11, orden_savgol=3):
    for sub in range(amplitudes_array.shape[1]):
        amplitudes_array[:, sub] = hampel_filter(amplitudes_array[:, sub], ventana_hampel, umbral_hampel)
        amplitudes_array[:, sub] = suavizar_savgol(amplitudes_array[:, sub], ventana_savgol, orden_savgol)
    return amplitudes_array

def extraer_features(ventana_amplitudes):
    features = []
    ventana = np.array(ventana_amplitudes)

    std_por_sub = np.std(ventana, axis=0)
    mean_por_sub = np.mean(ventana, axis=0)
    min_por_sub = np.min(ventana, axis=0)
    max_por_sub = np.max(ventana, axis=0)
    q1_por_sub = np.percentile(ventana, 25, axis=0)
    q3_por_sub = np.percentile(ventana, 75, axis=0)
    iqr_por_sub = q3_por_sub - q1_por_sub

    diffs = np.diff(ventana, axis=0)
    euc_distances = np.sqrt(np.sum(diffs ** 2, axis=1))
    euc_median = np.median(euc_distances)
    euc_std = np.std(euc_distances)

    doppler_energy = []
    for sub in range(ventana.shape[1]):
        fft_vals = np.abs(np.fft.fft(ventana[:, sub]))
        low_freq_energy = np.sum(fft_vals[1:6] ** 2)
        doppler_energy.append(low_freq_energy)
    doppler_mean = np.mean(doppler_energy)

    correlaciones = []
    for i in range(ventana.shape[1] - 1):
        corr = np.corrcoef(ventana[:, i], ventana[:, i + 1])[0, 1]
        if not np.isnan(corr):
            correlaciones.append(corr)
    corr_mean = np.mean(correlaciones) if correlaciones else 0

    features.extend(std_por_sub.tolist())
    features.extend(mean_por_sub.tolist())
    features.extend(iqr_por_sub.tolist())
    features.extend(min_por_sub.tolist())
    features.extend(max_por_sub.tolist())
    features.append(euc_median)
    features.append(euc_std)
    features.append(doppler_mean)
    features.append(corr_mean)

    return features
