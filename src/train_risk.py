"""Entrenamiento reproducible del modelo principal de ForestGuard."""

import json
import hashlib
from pathlib import Path
from datetime import datetime

import joblib
import numpy as np
import pandas as pd
import sklearn

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    average_precision_score,
    roc_auc_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    f1_score,
    fbeta_score,
    accuracy_score,
    balanced_accuracy_score,
    brier_score_loss,
    confusion_matrix,
)

from src.features import (
    construir_caracteristicas,
    VARIABLES_NUMERICAS,
    VARIABLES_CATEGORICAS,
    VARIABLES_PREDICTORAS,
)

ROOT = Path(__file__).resolve().parents[1]

CONFIGURACION = {
    "C": 10.0,
    "class_weight": None,
    "max_iter": 3000,
    "random_state": 42,
}


def calcular_metricas(y, pred, scores):
    tn, fp, fn, tp = confusion_matrix(
        y, pred, labels=[0, 1]
    ).ravel()

    return {
        "accuracy": float(accuracy_score(y, pred)),
        "precision": float(precision_score(
            y, pred, zero_division=0
        )),
        "recall": float(recall_score(
            y, pred, zero_division=0
        )),
        "f1": float(f1_score(
            y, pred, zero_division=0
        )),
        "f2": float(fbeta_score(
            y, pred, beta=2, zero_division=0
        )),
        "balanced_accuracy": float(
            balanced_accuracy_score(y, pred)
        ),
        "roc_auc": float(roc_auc_score(y, scores)),
        "average_precision": float(
            average_precision_score(y, scores)
        ),
        "brier": float(brier_score_loss(y, scores)),
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp),
        "observaciones_priorizadas": int(pred.sum()),
    }


def seleccionar_umbral(y, scores):
    p, r, umbrales = precision_recall_curve(y, scores)

    p, r = p[:-1], r[:-1]

    f2 = np.divide(
        5 * p * r,
        4 * p + r,
        out=np.zeros_like(umbrales),
        where=(4 * p + r) > 0
    )

    return float(umbrales[np.argmax(f2)])


def entrenar(archivo, destino):
    archivo = Path(archivo)
    destino = Path(destino)

    hash_original = hashlib.sha256(
        archivo.read_bytes()
    ).hexdigest()

    df = construir_caracteristicas(
        pd.read_csv(archivo)
    )

    if not df["incendio"].isin([0, 1]).all():
        raise ValueError("Variable objetivo incorrecta.")

    train = df["fecha"].dt.year.isin([2022, 2023])
    val = df["fecha"].dt.year.eq(2024)
    test = df["fecha"].dt.year.eq(2025)

    if not (train | val | test).all():
        raise ValueError("Periodo temporal no contemplado.")

    for mask in (train, val, test):
        if df.loc[mask, "incendio"].nunique() != 2:
            raise ValueError(
                "Cada periodo requiere ambas clases."
            )

    X_train = df.loc[train, VARIABLES_PREDICTORAS]
    y_train = df.loc[train, "incendio"]

    X_val = df.loc[val, VARIABLES_PREDICTORAS]
    y_val = df.loc[val, "incendio"]

    X_test = df.loc[test, VARIABLES_PREDICTORAS]
    y_test = df.loc[test, "incendio"]

    preprocesador = ColumnTransformer([
        ("numericas", StandardScaler(),
         VARIABLES_NUMERICAS),

        ("categoricas",
         OneHotEncoder(handle_unknown="ignore"),
         VARIABLES_CATEGORICAS)
    ])

    modelo = Pipeline([
        ("preprocesamiento", preprocesador),
        ("modelo", LogisticRegression(**CONFIGURACION))
    ])

    print("Entrenando modelo principal...", flush=True)

    modelo.fit(X_train, y_train)

    scores_val = modelo.predict_proba(X_val)[:, 1]

    umbral = seleccionar_umbral(y_val, scores_val)

    scores_test = modelo.predict_proba(X_test)[:, 1]

    metricas_val = calcular_metricas(
        y_val,
        (scores_val >= umbral).astype(int),
        scores_val
    )

    metricas_test = calcular_metricas(
        y_test,
        (scores_test >= umbral).astype(int),
        scores_test
    )

    prevalencia = float(y_train.mean())

    frecuencia_mensual = (
        df.loc[train]
        .groupby("mes")["incendio"]
        .mean()
    )

    scores_dummy = np.full(len(y_test), prevalencia)

    scores_estacional = (
        df.loc[test, "mes"]
        .map(frecuencia_mensual)
        .fillna(prevalencia)
        .to_numpy()
    )

    brier_dummy = brier_score_loss(y_test, scores_dummy)

    brier_estacional = brier_score_loss(
        y_test, scores_estacional
    )

    metadatos = {
        "modelo": "Regresion Logistica",
        "configuracion": CONFIGURACION,
        "variables": list(VARIABLES_PREDICTORAS),
        "umbral": umbral,
        "criterio_umbral": "F2",
        "entrenamiento": "2022-2023",
        "validacion": "2024",
        "evaluacion": "2025",
        "metricas_validacion": metricas_val,
        "metricas_evaluacion": metricas_test,
        "brier_skill_dummy": float(
            1 - metricas_test["brier"] / brier_dummy
        ),
        "brier_skill_estacional": float(
            1 - metricas_test["brier"] / brier_estacional
        ),
        "dataset_sha256": hash_original,
        "version_sklearn": sklearn.__version__,
        "version_pandas": pd.__version__,
        "version_numpy": np.__version__,
        "version_joblib": joblib.__version__,
        "fecha_generacion": (
            datetime.now().astimezone().isoformat()
        ),
        "calibracion_aplicada": False,
        "uso": "Prototipo academico experimental",
        "limitacion": (
            "Evaluacion retrospectiva sobre territorios "
            "representados. No constituye una alerta oficial."
        )
    }

    assert hash_original == hashlib.sha256(
        archivo.read_bytes()
    ).hexdigest()

    destino.mkdir(parents=True, exist_ok=True)

    ruta_modelo = destino / "modelo_riesgo.joblib"

    joblib.dump(modelo, ruta_modelo, compress=3)

    (destino / "metricas_riesgo.json").write_text(
        json.dumps(
            metadatos,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    # Cargar exclusivamente el artefacto generado localmente.
    recuperado = joblib.load(ruta_modelo)

    np.testing.assert_allclose(
        modelo.predict_proba(X_test.iloc[:100]),
        recuperado.predict_proba(X_test.iloc[:100])
    )

    print("\nUmbral F2:", umbral)

    print("\nMetricas de evaluacion:")
    print(pd.Series(metricas_test).to_string())

    print("\nEntrenamiento y exportacion: OK")

    return metadatos


if __name__ == "__main__":
    entrenar(
        ROOT / "data/processed/"
        "forestguard_dataset_riesgo_2022_2025.csv",
        ROOT / "models"
    )
