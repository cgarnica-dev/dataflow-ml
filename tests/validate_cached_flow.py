"""Reproduce BD 04 -> ML 06 usando entradas reales y clima previamente descargado."""
import hashlib
import os
from pathlib import Path
import subprocess

import pandas as pd

from test_dataset_connection import execute_cell, BD, ML, REPO, RISK

root_env = os.environ.get("FORESTGUARD_ROOT")

if not root_env:
    raise ValueError(
        "Define FORESTGUARD_ROOT con un directorio aislado."
    )

root = Path(root_env).expanduser().resolve()

if root == REPO.resolve():
    raise ValueError(
        "La reproduccion debe ejecutarse fuera del repositorio."
    )

os.environ["FORESTGUARD_ROOT"] = str(root)
print("Versión Git (HEAD):", subprocess.check_output(
    ["git", "rev-parse", "--short", "HEAD"], cwd=REPO, text=True).strip())
print("Estado:", "cambios locales sin commit" if subprocess.check_output(
    ["git", "status", "--porcelain"], cwd=REPO, text=True).strip() else "commit limpio")

ns = {"pd": pd, "display": lambda *_: None}
for index in (4, 6, 8, 10, 12):
    execute_cell(BD, index, ns)

processed = Path(ns["PROCESSED"])
cache = processed / f"clima_cantones_{ns['fecha_inicio']:%Y-%m-%d}_{ns['fecha_fin']:%Y-%m-%d}.csv"
if not cache.is_file():
    raise FileNotFoundError(f"Falta clima local: {cache}. No se llamará a la API.")
for index in (16, 18, 20):
    execute_cell(BD, index, ns)

risk = ns["df_riesgo"]
keys = ["provincia", "canton", "fecha"]
weather = ["temperatura_media", "humedad_media", "precipitacion", "viento_max"]
if risk.duplicated(keys).any() or risk[weather].isna().any().any():
    raise ValueError("La integración dejó duplicados o clima incompleto.")
if len(risk) != len(ns["calendario"]) or risk["incendio"].sum() != ns["calendario"]["incendio"].sum():
    raise ValueError("Se perdieron observaciones del calendario o positivos.")
print("Cobertura meteorológica completa (%):", risk[weather].notna().all(axis=1).mean() * 100)
print("Cantones:", risk[["provincia", "canton"]].drop_duplicates().shape[0])
print("Positivos conservados:", int(risk["incendio"].sum()))
print("Duplicados cantón-día:", risk.duplicated(keys).sum())

# Guardado real del módulo BD 04, seguido de la carga del ML 06.
execute_cell(BD, 26, ns)
ml = {"pd": pd, "display": lambda *_: None}
for index in (4, 6, 8):
    execute_cell(ML, index, ml)
pd.testing.assert_frame_equal(ml["df"], risk, check_dtype=False)
print("SHA256 dataset:", hashlib.sha256((processed / RISK).read_bytes()).hexdigest())
print("BD 04 -> ML 06: OK; entrenamiento no ejecutado; sin consulta nueva a API.")
