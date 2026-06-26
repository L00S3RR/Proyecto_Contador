import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import xgboost as xgb
import joblib
import os
from config import RUTA_FEATURES, RUTA_LABELS

def entrenar():
    print("=== Entrenamiento del Modelo de Conteo ===\n")

    X = np.load(RUTA_FEATURES)
    y = np.load(RUTA_LABELS)

    clases_originales = np.unique(y)
    print(f"Datos cargados: {X.shape[0]} muestras, {X.shape[1]} features")
    print(f"Clases originales: {clases_originales}")
    print(f"Distribucion: {dict(zip(*np.unique(y, return_counts=True)))}\n")

    mapeo_clases = {orig: i for i, orig in enumerate(clases_originales)}
    y_mapeadas = np.array([mapeo_clases[v] for v in y])

    X = np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0)

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    if len(np.unique(y_mapeadas)) < 2:
        print("Error: se necesita al menos 2 clases para entrenar")
        return None, None

    n_folds = min(3, min(np.unique(y_mapeadas, return_counts=True)[1]))
    if n_folds >= 2:
        cv = StratifiedKFold(n_splits=n_folds, shuffle=True, random_state=42)
        cv_scores = cross_val_score(
            xgb.XGBClassifier(
                n_estimators=200,
                max_depth=6,
                learning_rate=0.1,
                subsample=0.8,
                colsample_bytree=0.8,
                eval_metric='mlogloss',
                random_state=42
            ),
            X_scaled, y_mapeadas, cv=cv, scoring='accuracy'
        )
        print(f"CV Accuracy: {cv_scores.mean()*100:.2f}% (+/- {cv_scores.std()*100:.2f}%)\n")

    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y_mapeadas, test_size=0.2, random_state=42, stratify=y_mapeadas
    )

    print(f"Train: {len(X_train)} muestras")
    print(f"Test: {len(X_test)} muestras\n")

    modelo = xgb.XGBClassifier(
        n_estimators=200,
        max_depth=6,
        learning_rate=0.1,
        subsample=0.8,
        colsample_bytree=0.8,
        eval_metric='mlogloss',
        random_state=42
    )

    modelo.fit(
        X_train, y_train,
        eval_set=[(X_test, y_test)],
        verbose=False
    )

    inverso_mapeo = {v: k for k, v in mapeo_clases.items()}

    y_pred_mapeadas = modelo.predict(X_test)
    y_pred = np.array([inverso_mapeo[v] for v in y_pred_mapeadas])
    y_test_original = np.array([inverso_mapeo[v] for v in y_test])

    accuracy = accuracy_score(y_test_original, y_pred)

    print(f"Accuracy en test: {accuracy*100:.2f}%\n")
    print("Reporte de clasificacion:")
    print(classification_report(y_test_original, y_pred))
    print("Matriz de confusion:")
    print(confusion_matrix(y_test_original, y_pred))

    os.makedirs("D:/proyecto_contador/modelo", exist_ok=True)
    joblib.dump(modelo, "D:/proyecto_contador/modelo/modelo_xgboost.pkl")
    joblib.dump(scaler, "D:/proyecto_contador/modelo/scaler.pkl")
    joblib.dump(inverso_mapeo, "D:/proyecto_contador/modelo/inverso_mapeo.pkl")
    print("\nModelo guardado en D:/proyecto_contador/modelo/")

    return modelo, scaler, inverso_mapeo

if __name__ == "__main__":
    modelo, scaler, inverso_mapeo = entrenar()
