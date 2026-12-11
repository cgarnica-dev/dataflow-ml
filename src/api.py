"""API REST del prototipo experimental ForestGuard."""

import json
from datetime import date
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from src.features import (
    construir_caracteristicas,
    VARIABLES_PREDICTORAS,
)

from src.train_impact import (
    preparar,
    VARIABLES as VARIABLES_IMPACTO,
)

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"
DATA = ROOT / "data" / "processed"

NOMBRES = ("riesgo", "hectareas", "afectacion")

AVISO = (
    "Prototipo academico experimental. "
    "No constituye una alerta oficial."
)

app = FastAPI(
    title="ForestGuard API",
    description=(
        "Sistema experimental de analisis "
        "de incendios forestales en Ecuador."
    ),
    version="0.1.0",
)


@lru_cache(maxsize=3)
def cargar_metadata(nombre):

    archivo = MODELS / f"metricas_{nombre}.json"

    if not archivo.is_file():
        raise HTTPException(
            status_code=503,
            detail=f"Metricas de {nombre} no disponibles."
        )

    return json.loads(
        archivo.read_text(encoding="utf-8")
    )


@lru_cache(maxsize=3)
def cargar_modelo(nombre):

    archivo = MODELS / f"modelo_{nombre}.joblib"

    if not archivo.is_file():
        raise HTTPException(
            status_code=503,
            detail=f"Modelo {nombre} no disponible."
        )

    # Solo artefactos confiables generados localmente.
    modelo = joblib.load(archivo)

    metadata = cargar_metadata(nombre)

    if list(modelo.feature_names_in_) != metadata["variables"]:
        raise HTTPException(
            status_code=503,
            detail="Modelo y metadatos incompatibles."
        )

    return modelo


@lru_cache(maxsize=1)
def datos_riesgo():

    archivo = DATA / (
        "forestguard_dataset_riesgo_2022_2025.csv"
    )

    if not archivo.is_file():
        raise HTTPException(
            status_code=503,
            detail="Dataset meteorologico no disponible."
        )

    return construir_caracteristicas(
        pd.read_csv(archivo)
    )


@lru_cache(maxsize=1)
def datos_impacto():

    archivo = DATA / (
        "incendios_forestales_2022_2025_limpio.csv"
    )

    if not archivo.is_file():
        raise HTTPException(
            status_code=503,
            detail="Dataset de incendios no disponible."
        )

    df = preparar(pd.read_csv(archivo))

    df["fecha_evento"] = pd.to_datetime(
        df["fecha_evento"]
    )

    return df



FRONTEND = ROOT / "frontend"

app.mount(
    "/static",
    StaticFiles(directory=FRONTEND),
    name="static",
)


@app.get("/", include_in_schema=False)
def inicio():
    return FileResponse(FRONTEND / "index.html")


@app.get("/api/health")
def health():

    disponibles = {
        nombre: (
            (MODELS / f"modelo_{nombre}.joblib").is_file()
            and
            (MODELS / f"metricas_{nombre}.json").is_file()
        )
        for nombre in NOMBRES
    }

    return {
        "estado": (
            "disponible"
            if all(disponibles.values())
            else "incompleto"
        ),
        "artefactos_presentes": disponibles,
        "modo": "experimental",
    }


@app.get("/api/modelos")
def modelos():

    return {
        nombre: cargar_metadata(nombre)
        for nombre in NOMBRES
    }


@app.get("/api/territorios")
def territorios():

    df = datos_riesgo()



    pares = (
        df[["provincia", "canton"]]
        .drop_duplicates()
        .sort_values(["provincia", "canton"])
    )

    return {
        "total": len(pares),
        "fecha_minima": str(df["fecha"].min().date()),
        "fecha_maxima": str(df["fecha"].max().date()),
        "territorios": pares.to_dict("records"),
    }



def periodo_modelo(fecha):
    if fecha.year in (2022, 2023):
        return "Entrenamiento"
    if fecha.year == 2024:
        return "Validacion"
    return "Evaluacion retrospectiva"


@app.get("/api/riesgo")
def consultar_riesgo(
    provincia: str,
    canton: str,
    fecha: date,
):

    if fecha.year not in (2022, 2023, 2024, 2025):
        raise HTTPException(
            status_code=422,
            detail="Fecha fuera del periodo disponible."
        )

    df = datos_riesgo()

    fila = df.loc[
        df["provincia"].eq(provincia)
        & df["canton"].eq(canton)
        & df["fecha"].eq(pd.Timestamp(fecha))
    ]

    if len(fila) != 1:
        raise HTTPException(
            status_code=404,
            detail="No existe una observacion para la consulta."
        )

    modelo = cargar_modelo("riesgo")
    metadata = cargar_metadata("riesgo")

    score = float(
        modelo.predict_proba(
            fila[VARIABLES_PREDICTORAS]
        )[0, 1]
    )

    umbral = float(metadata["umbral"])

    return {
        "provincia": provincia,
        "canton": canton,
        "fecha": fecha.isoformat(),
        "periodo_modelo": periodo_modelo(fecha),
        "puntuacion_riesgo": score,
        "umbral": umbral,
        "prioridad_experimental": score >= umbral,
        "incendio_registrado": bool(
            fila["incendio"].iloc[0]
        ),
        "calibracion_independiente": False,
        "tipo_consulta": "Retrospectiva",
        "aviso": AVISO,
    }


@app.get("/api/impacto")
def consultar_impacto(
    provincia: str,
    canton: str,
    fecha: date,
):

    if fecha.year not in (2022, 2023, 2024, 2025):
        raise HTTPException(
            status_code=422,
            detail="Fecha fuera del periodo disponible."
        )

    df = datos_impacto()

    filas = df.loc[
        df["provincia"].eq(provincia)
        & df["canton"].eq(canton)
        & df["fecha_evento"].dt.normalize().eq(
            pd.Timestamp(fecha)
        )
    ]

    if filas.empty:
        raise HTTPException(
            status_code=404,
            detail="No existen incendios registrados para la consulta."
        )

    regresor = cargar_modelo("hectareas")
    clasificador = cargar_modelo("afectacion")

    muestra = filas.head(20)

    X = muestra[VARIABLES_IMPACTO]

    hectareas = np.maximum(
        regresor.predict(X), 0
    )

    niveles = clasificador.predict(X)

    resultados = []

    for i, (_, fila) in enumerate(muestra.iterrows()):

        resultados.append({
            "registro": i + 1,
            "hectareas_estimadas": float(hectareas[i]),
            "hectareas_registradas": float(
                fila["hadecobert"]
            ),
            "nivel_estimado": str(niveles[i]),
            "nivel_registrado": str(
                fila["nivelinf"]
            ),
        })

    return {
        "provincia": provincia,
        "canton": canton,
        "fecha": fecha.isoformat(),
        "periodo_modelo": periodo_modelo(fecha),
        "total_registros": len(filas),
        "registros_mostrados": len(muestra),
        "resultados": resultados,
        "tipo_consulta": (
            "Analisis condicionado a incendios registrados"
        ),
        "aviso": AVISO,
    }
