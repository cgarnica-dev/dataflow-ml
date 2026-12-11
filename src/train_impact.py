"""Modelos complementarios de afectacion de ForestGuard."""

import json
import hashlib
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.compose import TransformedTargetRegressor

from sklearn.dummy import DummyRegressor, DummyClassifier

from sklearn.linear_model import (
    LinearRegression,
    LogisticRegression,
)

from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor,
    RandomForestClassifier,
)

from sklearn.tree import DecisionTreeClassifier

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
)

ROOT = Path(__file__).resolve().parents[1]

NUMERICAS = [
    "mes_sin",
    "mes_cos",
    "dia_anio_sin",
    "dia_anio_cos",
    "latitud",
    "longitud",
]

CATEGORICAS = [
    "provincia",
    "canton",
    "region",
]

VARIABLES = NUMERICAS + CATEGORICAS

CLASES = ["Nivel 1", "Nivel 2", "Nivel 3"]


def preparar(datos):

    df = datos.copy()

    requeridas = {
        "fecha_evento",
        "latitud",
        "longitud",
        "provincia",
        "canton",
        "region",
        "hadecobert",
        "nivelinf",
    }

    faltantes = requeridas - set(df.columns)

    if faltantes:
        raise ValueError(
            f"Columnas faltantes: {sorted(faltantes)}"
        )

    fecha = pd.to_datetime(
        df["fecha_evento"],
        errors="raise"
    )

    if fecha.isna().any():
        raise ValueError("Existen fechas faltantes.")

    df["periodo"] = fecha.dt.year

    mes = fecha.dt.month - 1
    dia = fecha.dt.day_of_year - 1

    dias_anio = np.where(
        fecha.dt.is_leap_year, 366, 365
    )

    df["mes_sin"] = np.sin(2 * np.pi * mes / 12)
    df["mes_cos"] = np.cos(2 * np.pi * mes / 12)

    df["dia_anio_sin"] = np.sin(
        2 * np.pi * dia / dias_anio
    )

    df["dia_anio_cos"] = np.cos(
        2 * np.pi * dia / dias_anio
    )

    return df


def preprocesador():

    return ColumnTransformer([
        (
            "numericas",
            Pipeline([
                ("imputacion",
                 SimpleImputer(strategy="median")),
                ("escalado", StandardScaler()),
            ]),
            NUMERICAS
        ),
        (
            "categoricas",
            Pipeline([
                ("imputacion",
                 SimpleImputer(strategy="most_frequent")),
                ("encoder",
                 OneHotEncoder(handle_unknown="ignore")),
            ]),
            CATEGORICAS
        ),
    ])


def dividir(df, objetivo):

    partes = [
        df["periodo"].isin([2022, 2023]),
        df["periodo"].eq(2024),
        df["periodo"].eq(2025),
    ]

    if not (partes[0] | partes[1] | partes[2]).all():
        raise ValueError("Periodo no contemplado.")

    if any(not mask.any() for mask in partes):
        raise ValueError("Falta un periodo de evaluacion.")

    return [
        (
            df.loc[mask, VARIABLES],
            df.loc[mask, objetivo]
        )
        for mask in partes
    ]


def metricas_regresion(y, pred):

    return {
        "MAE": float(mean_absolute_error(y, pred)),
        "RMSE": float(
            np.sqrt(mean_squared_error(y, pred))
        ),
        "R2": float(r2_score(y, pred)),
    }


def metricas_clasificacion(y, pred):

    return {
        "Accuracy": float(accuracy_score(y, pred)),
        "Balanced Accuracy": float(
            balanced_accuracy_score(y, pred)
        ),
        "Precision macro": float(precision_score(
            y, pred, average="macro",
            zero_division=0
        )),
        "Recall macro": float(recall_score(
            y, pred, average="macro",
            zero_division=0
        )),
        "F1 macro": float(f1_score(
            y, pred, average="macro",
            zero_division=0
        )),
    }


def entrenar_regresion(df):

    df = df.copy()

    df["hadecobert"] = pd.to_numeric(
        df["hadecobert"], errors="raise"
    )

    if (
        not np.isfinite(df["hadecobert"]).all()
        or df["hadecobert"].lt(0).any()
    ):
        raise ValueError("Hectareas invalidas.")

    (
        (X_train, y_train),
        (X_val, y_val),
        (X_test, y_test)
    ) = dividir(df, "hadecobert")

    algoritmos = {
        "Regresion Lineal": LinearRegression(),

        "Random Forest": RandomForestRegressor(
            n_estimators=150,
            max_depth=12,
            min_samples_leaf=5,
            random_state=42,
            n_jobs=-1
        ),

        "Gradient Boosting": GradientBoostingRegressor(
            n_estimators=100,
            max_depth=3,
            random_state=42
        ),
    }

    candidatos = {
        "Baseline media": DummyRegressor(
            strategy="mean"
        ),
        "Baseline mediana": DummyRegressor(
            strategy="median"
        ),
    }

    for nombre, algoritmo in algoritmos.items():

        candidatos[nombre] = clone(algoritmo)

        candidatos[nombre + " + log1p"] = (
            TransformedTargetRegressor(
                regressor=clone(algoritmo),
                func=np.log1p,
                inverse_func=np.expm1
            )
        )

    resultados = []
    entrenados = {}

    for nombre, algoritmo in candidatos.items():

        print("ML04:", nombre, flush=True)

        modelo = Pipeline([
            ("preprocesamiento", preprocesador()),
            ("modelo", algoritmo)
        ])

        modelo.fit(X_train, y_train)

        pred = np.maximum(
            modelo.predict(X_val), 0
        )

        resultados.append({
            "Modelo": nombre,
            **metricas_regresion(y_val, pred)
        })

        entrenados[nombre] = modelo

    tabla = pd.DataFrame(resultados).sort_values(
        ["MAE", "RMSE"]
    )

    mejor = tabla.iloc[0]["Modelo"]
    modelo = entrenados[mejor]

    evaluacion = []

    for nombre in dict.fromkeys([
        mejor,
        "Baseline media",
        "Baseline mediana"
    ]):

        pred = np.maximum(
            entrenados[nombre].predict(X_test), 0
        )

        evaluacion.append({
            "Modelo": nombre,
            **metricas_regresion(y_test, pred)
        })

    print("\nML04 - VALIDACION 2024")
    print(tabla.round(5).to_string(index=False))

    print("\nML04 - EVALUACION 2025")
    print(pd.DataFrame(evaluacion).round(5)
          .to_string(index=False))

    return modelo, {
        "modelo": mejor,
        "criterio_seleccion": "MAE",
        "variables": VARIABLES,
        "validacion": tabla.to_dict("records"),
        "evaluacion": evaluacion,
        "registros_entrenamiento": len(y_train),
        "registros_validacion": len(y_val),
        "registros_evaluacion": len(y_test),
        "unidad": "hectareas",
        "limite_inferior_prediccion": 0,
        "uso": "Estimacion experimental de afectacion",
    }


def entrenar_clasificacion(df):

    df = df.loc[df["nivelinf"].isin(CLASES)].copy()

    (
        (X_train, y_train),
        (X_val, y_val),
        (X_test, y_test)
    ) = dividir(df, "nivelinf")

    for etiquetas in (y_train, y_val, y_test):

        if set(etiquetas.unique()) != set(CLASES):
            raise ValueError(
                "Un periodo no contiene las tres clases."
            )

    candidatos = {
        "Baseline": DummyClassifier(
            strategy="most_frequent"
        ),

        "Regresion Logistica": LogisticRegression(
            max_iter=3000,
            class_weight="balanced",
            random_state=42
        ),

        "Arbol de Decision": DecisionTreeClassifier(
            max_depth=10,
            min_samples_leaf=10,
            class_weight="balanced",
            random_state=42
        ),

        "Random Forest": RandomForestClassifier(
            n_estimators=150,
            max_depth=12,
            min_samples_leaf=5,
            class_weight="balanced",
            random_state=42,
            n_jobs=-1
        ),
    }

    resultados = []
    entrenados = {}

    for nombre, algoritmo in candidatos.items():

        print("ML05:", nombre, flush=True)

        modelo = Pipeline([
            ("preprocesamiento", preprocesador()),
            ("modelo", algoritmo)
        ])

        modelo.fit(X_train, y_train)

        pred = modelo.predict(X_val)

        resultados.append({
            "Modelo": nombre,
            **metricas_clasificacion(y_val, pred)
        })

        entrenados[nombre] = modelo

    tabla = pd.DataFrame(resultados).sort_values(
        "F1 macro", ascending=False
    )

    mejor = tabla.iloc[0]["Modelo"]
    modelo = entrenados[mejor]

    evaluacion = []

    for nombre in dict.fromkeys([mejor, "Baseline"]):

        pred = entrenados[nombre].predict(X_test)

        evaluacion.append({
            "Modelo": nombre,
            **metricas_clasificacion(y_test, pred)
        })

    pred = modelo.predict(X_test)

    reporte = classification_report(
        y_test,
        pred,
        labels=CLASES,
        output_dict=True,
        zero_division=0
    )

    matriz = confusion_matrix(
        y_test,
        pred,
        labels=CLASES
    ).tolist()

    print("\nML05 - VALIDACION 2024")
    print(tabla.round(5).to_string(index=False))

    print("\nML05 - EVALUACION 2025")
    print(pd.DataFrame(evaluacion).round(5)
          .to_string(index=False))

    print("\nReporte por clase:")
    print(classification_report(
        y_test, pred,
        labels=CLASES,
        zero_division=0
    ))

    return modelo, {
        "modelo": mejor,
        "criterio_seleccion": "F1 macro",
        "variables": VARIABLES,
        "clases": CLASES,
        "validacion": tabla.to_dict("records"),
        "evaluacion": evaluacion,
        "reporte_clasificacion": reporte,
        "matriz_confusion": matriz,
        "registros_entrenamiento": len(y_train),
        "registros_validacion": len(y_val),
        "registros_evaluacion": len(y_test),
        "uso": "Clasificacion experimental de afectacion",
    }


def ejecutar(archivo, destino):

    archivo = Path(archivo)
    destino = Path(destino)

    hash_original = hashlib.sha256(
        archivo.read_bytes()
    ).hexdigest()

    df = preparar(pd.read_csv(archivo))

    destino.mkdir(parents=True, exist_ok=True)

    tareas = [
        ("hectareas", entrenar_regresion),
        ("afectacion", entrenar_clasificacion),
    ]

    for nombre, entrenar in tareas:

        modelo, metadata = entrenar(df)

        metadata["dataset_sha256"] = hash_original
        metadata["entrenamiento"] = "2022-2023"
        metadata["validacion_periodo"] = "2024"
        metadata["evaluacion_periodo"] = "2025"
        metadata["limitacion"] = (
            "Analisis condicionado a incendios registrados. "
            "No representa la probabilidad de ocurrencia."
        )

        ruta_modelo = destino / f"modelo_{nombre}.joblib"

        muestra = df.loc[
            df["periodo"].eq(2025), VARIABLES
        ].head(20)

        pred_original = modelo.predict(muestra)

        joblib.dump(modelo, ruta_modelo, compress=3)

        recuperado = joblib.load(ruta_modelo)

        if nombre == "hectareas":
            np.testing.assert_allclose(
                recuperado.predict(muestra),
                pred_original
            )
        else:
            np.testing.assert_array_equal(
                recuperado.predict(muestra),
                pred_original
            )

        (destino / f"metricas_{nombre}.json").write_text(
            json.dumps(
                metadata,
                ensure_ascii=False,
                indent=2,
                allow_nan=False
            ),
            encoding="utf-8"
        )

        print("\nModelo seleccionado:", metadata["modelo"])
        print("Exportacion y recuperacion: OK")

    assert hash_original == hashlib.sha256(
        archivo.read_bytes()
    ).hexdigest()

    print("\nIntegridad del dataset: OK")
    print("MODELOS COMPLEMENTARIOS: OK")


if __name__ == "__main__":

    ejecutar(
        ROOT / "data/processed/"
        "incendios_forestales_2022_2025_limpio.csv",
        ROOT / "models"
    )
