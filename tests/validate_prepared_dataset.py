"""Valida la entrada real de ML 06 y su separación temporal (sin entrenar)."""
import hashlib
import os
from pathlib import Path
import subprocess

import pandas as pd
from test_dataset_connection import execute_cell, BD, ML, REPO, CLEAN, RISK

os.environ.setdefault("FORESTGUARD_ROOT", str(REPO))
root = Path(os.environ["FORESTGUARD_ROOT"])
print("Versión Git (HEAD):", subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, text=True).strip())
print("Estado:", "cambios locales sin commit" if subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO, text=True).strip() else "commit limpio")
ns = {"pd": pd, "display": lambda *_: None}
print("\n--- ML 06: carga y división temporal ---")
for index in (4, 6, 8):
    execute_cell(ML, index, ns)
df = ns["df"]
risk = root / "data" / "processed" / RISK
print("SHA256 dataset:", hashlib.sha256(risk.read_bytes()).hexdigest())
print("Duplicados cantón-día:", df.duplicated(["provincia", "canton", "fecha"]).sum())
print("Cantones:", df[["provincia", "canton"]].drop_duplicates().shape[0])
print("Positivos:", int(df["incendio"].sum()))
print("Periodo:", df["fecha"].min().date(), "a", df["fecha"].max().date())
print("Carga y separación temporal: OK. Entrenamiento: no ejecutado.")
print("\n--- BD 04: comprobación de entrada ---")
try:
    execute_cell(BD, 4, {"pd": pd, "display": lambda *_: None})
except (ValueError, FileNotFoundError) as exc:
    print("BLOQUEO:", exc)
    print("Pendiente: recuperar salida original de BD 02 y regenerar BD 04.")
    raise SystemExit(1)
print("Entrada BD 04: OK. API Open-Meteo no ejecutada.")
