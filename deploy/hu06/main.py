"""ForestGuard - API de riesgo de incendio forestal (FastAPI).
El modelo se descarga desde Amazon S3 usando el rol IAM de la instancia EC2
(sin credenciales en el codigo)."""
import io
import math
import os
from datetime import date
from typing import Optional

import boto3
import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BUCKET = os.getenv("MODEL_BUCKET")
KEY = os.getenv("MODEL_KEY", "forestguard_model.joblib")
LOCAL_PATH = os.getenv("MODEL_LOCAL_PATH")  # solo para pruebas locales
BASE = os.path.dirname(os.path.abspath(__file__))

app = FastAPI(title="ForestGuard API")
paquete: dict = {}


def cargar_modelo() -> dict:
    if LOCAL_PATH:
        origen = f"local:{LOCAL_PATH}"
        obj = joblib.load(LOCAL_PATH)
    else:
        if not BUCKET:
            raise RuntimeError("Defina la variable de entorno MODEL_BUCKET")
        s3 = boto3.client("s3")  # credenciales del rol IAM de la instancia
        buf = io.BytesIO()
        s3.download_fileobj(BUCKET, KEY, buf)
        buf.seek(0)
        origen = f"s3://{BUCKET}/{KEY}"
        obj = joblib.load(buf)
    obj["_origen"] = origen
    return obj


@app.on_event("startup")
def _startup():
    paquete.update(cargar_modelo())


class Entrada(BaseModel):
    fecha: date
    provincia: str
    canton: str
    latitud: float = Field(ge=-5, le=2)
    longitud: float = Field(ge=-93, le=-75)
    temperatura_media: float
    humedad_media: float = Field(ge=0, le=100)
    precipitacion: float = Field(ge=0)
    viento_max: float = Field(ge=0)
    precip_7d: float = Field(ge=0)
    precip_30d: float = Field(ge=0)
    dias_sin_lluvia: int = Field(ge=0)
    temp_7d: float
    humedad_7d: float = Field(ge=0, le=100)


@app.get("/health")
def health():
    return {"status": "ok", "modelo": paquete.get("modelo"), "origen": paquete.get("_origen")}


@app.get("/api/info")
def info():
    ubic: dict[str, list[str]] = {}
    for prov, cant in paquete["ubicaciones"]:
        ubic.setdefault(prov, []).append(cant)
    return {
        "modelo": paquete["modelo"],
        "origen": paquete["_origen"],
        "features": paquete["features"],
        "metricas": paquete["metricas"],
        "ubicaciones": ubic,
        "ejemplo": paquete["ejemplo"],
    }


@app.post("/api/predict")
def predict(e: Entrada):
    mes = e.fecha.month
    fila = e.model_dump()
    fila["mes_sin"] = math.sin(2 * math.pi * mes / 12)
    fila["mes_cos"] = math.cos(2 * math.pi * mes / 12)
    fila["dia_semana"] = e.fecha.weekday()  # lunes=0, igual que pandas
    X = pd.DataFrame([fila])[paquete["features"]]
    pipe = paquete["pipeline"]
    prob = float(pipe.predict_proba(X)[0, 1])
    clase = int(pipe.predict(X)[0])
    return {
        "prediccion": clase,
        "etiqueta": "Riesgo de incendio" if clase == 1 else "Sin riesgo de incendio",
        "probabilidad": round(prob, 4),
        "modelo": paquete["modelo"],
        "entradas_modelo": {k: fila[k] for k in paquete["features"]},
    }


@app.get("/")
def index():
    return FileResponse(os.path.join(BASE, "static", "index.html"))


app.mount("/static", StaticFiles(directory=os.path.join(BASE, "static")), name="static")
