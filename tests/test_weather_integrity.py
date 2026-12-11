"""Pruebas de integridad meteorologica de BD 04."""

import json
import unittest
from pathlib import Path

import pandas as pd


REPO = Path(__file__).resolve().parents[1]

NOTEBOOK = (
    REPO / "notebooks" / "Big Data"
    / "04_dataset_riesgo.ipynb"
)


class TestWeatherIntegrity(unittest.TestCase):

    def setUp(self):
        nb = json.loads(
            NOTEBOOK.read_text(encoding="utf-8")
        )

        self.codigo = "".join(
            nb["cells"][20]["source"]
        )

        fechas = pd.to_datetime([
            "2025-01-01",
            "2025-01-02"
        ])

        self.calendario = pd.DataFrame({
            "provincia": ["Demo", "Demo"],
            "canton": ["Demo A", "Demo A"],
            "fecha": fechas,
            "latitud": [-1.0, -1.0],
            "longitud": [-78.0, -78.0],
            "incendio": [0, 1]
        })

        self.clima = pd.DataFrame({
            "provincia": ["Demo", "Demo"],
            "canton": ["Demo A", "Demo A"],
            "fecha": fechas,
            "temperatura_media": [20.0, 21.0],
            "humedad_media": [60.0, 65.0],
            "precipitacion": [0.0, 1.0],
            "viento_max": [10.0, 12.0]
        })

    def ejecutar(self, clima):
        ns = {
            "pd": pd,
            "calendario": self.calendario.copy(),
            "df_clima": clima.copy(),
            "display": lambda *args: None
        }

        exec(self.codigo, ns)

        return ns["df_riesgo"]

    def test_integracion_completa(self):
        resultado = self.ejecutar(self.clima)

        self.assertEqual(len(resultado), 2)
        self.assertEqual(resultado["incendio"].sum(), 1)
        self.assertFalse(resultado.isna().any().any())

    def test_clima_incompleto(self):
        with self.assertRaises(ValueError):
            self.ejecutar(self.clima.iloc[:1])

    def test_claves_duplicadas(self):
        clima = pd.concat([
            self.clima,
            self.clima.iloc[:1]
        ], ignore_index=True)

        with self.assertRaises(ValueError):
            self.ejecutar(clima)

    def test_fecha_adicional(self):
        extra = self.clima.iloc[:1].copy()
        extra["fecha"] = pd.Timestamp("2025-01-03")

        clima = pd.concat([
            self.clima,
            extra
        ], ignore_index=True)

        with self.assertRaises(ValueError):
            self.ejecutar(clima)

    def test_valores_faltantes(self):
        clima = self.clima.copy()
        clima.loc[0, "temperatura_media"] = float("nan")

        with self.assertRaises(ValueError):
            self.ejecutar(clima)

    def test_valores_no_finitos(self):
        clima = self.clima.copy()
        clima.loc[0, "viento_max"] = float("inf")

        with self.assertRaises(ValueError):
            self.ejecutar(clima)


if __name__ == "__main__":
    unittest.main()
