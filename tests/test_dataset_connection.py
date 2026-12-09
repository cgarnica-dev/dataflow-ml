"""Pruebas de conexión de los notebooks, sin llamadas a APIs ni entrenamiento."""
import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd

REPO = Path(__file__).resolve().parents[1]
BD = REPO / "notebooks/Big Data/04_dataset_riesgo.ipynb"
ML = REPO / "notebooks/Machine Learning/06_modelo_riesgo_incendio.ipynb"
CLEAN = "incendios_forestales_2022_2025_limpio.csv"
RISK = "forestguard_dataset_riesgo_2022_2025.csv"


def execute_cell(notebook, index, namespace):
    cell = json.loads(notebook.read_text(encoding="utf-8"))["cells"][index]
    source = "".join(cell["source"])
    exec(compile(source, f"{notebook.name}:cell{index}", "exec"), namespace)


class DatasetConnectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.processed = self.root / "data" / "processed"
        self.processed.mkdir(parents=True)
        env = patch.dict(os.environ, {"FORESTGUARD_ROOT": str(self.root)})
        env.start()
        self.addCleanup(env.stop)
        self.ns = {"pd": pd, "display": lambda *_: None}

    def test_missing_input(self):
        with self.assertRaisesRegex(FileNotFoundError, CLEAN):
            execute_cell(BD, 4, self.ns)

    def test_wrong_schema(self):
        pd.DataFrame({"fecha": ["2025-01-01"]}).to_csv(self.processed / CLEAN, index=False)
        with self.assertRaisesRegex(ValueError, "Esquema incorrecto"):
            execute_cell(BD, 4, self.ns)

    def test_read_clean_and_connect_risk_output(self):
        # Datos sintéticos mínimos, exclusivos de la prueba de rutas.
        clean = pd.DataFrame({"año": [2025], "mes": [1], "dia": [1],
                              "provincia": ["P"], "canton": ["C"],
                              "latitud": [-1.0], "longitud": [-78.0]})
        clean.to_csv(self.processed / CLEAN, index=False)
        with contextlib.redirect_stdout(io.StringIO()):
            execute_cell(BD, 4, self.ns)
            self.assertEqual(len(self.ns["df"]), 1)
            risk = clean.drop(columns="dia").assign(
                fecha="2025-01-01", dia_semana=2, incendio=1,
                temperatura_media=20.0, humedad_media=50.0,
                precipitacion=0.0, viento_max=5.0,
            )
            self.ns["df_riesgo"] = risk
            execute_cell(BD, 26, self.ns)
            execute_cell(ML, 4, self.ns)
        self.assertTrue(self.ns["archivo"].samefile(self.processed / RISK))
        self.assertEqual(len(self.ns["df"]), 1)
        self.assertEqual(self.ns["df"]["incendio"].iloc[0], 1)


if __name__ == "__main__":
    unittest.main()
