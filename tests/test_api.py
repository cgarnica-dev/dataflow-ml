"""Pruebas de integracion de la API de ForestGuard."""

import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from fastapi.testclient import TestClient

from src.api import (
    app,
    VARIABLES_PREDICTORAS,
    VARIABLES_IMPACTO,
)


class ModeloRiesgoSintetico:

    def predict_proba(self, X):
        return np.tile([0.9, 0.1], (len(X), 1))


class ModeloHectareasSintetico:

    def predict(self, X):
        return np.full(len(X), 2.5)


class ModeloAfectacionSintetico:

    def predict(self, X):
        return np.full(len(X), "Nivel 2")


class TestAPI(unittest.TestCase):

    def setUp(self):

        self.client = TestClient(app)

        self.consulta = {
            "provincia": "Pichincha",
            "canton": "Quito",
            "fecha": "2025-01-15",
        }

        fila = {
            variable: 1.0
            for variable in VARIABLES_PREDICTORAS
        }

        fila.update({
            "provincia": "Pichincha",
            "canton": "Quito",
            "fecha": pd.Timestamp("2025-01-15"),
            "incendio": 1,
        })

        self.riesgo = pd.DataFrame([fila])

        fila = {
            variable: 1.0
            for variable in VARIABLES_IMPACTO
        }

        fila.update({
            "provincia": "Pichincha",
            "canton": "Quito",
            "region": "Sierra",
            "fecha_evento": pd.Timestamp("2025-01-15"),
            "hadecobert": 2.0,
            "nivelinf": "Nivel 1",
        })

        self.impacto = pd.DataFrame([fila])

    def test_pagina_principal(self):

        r = self.client.get("/")

        self.assertEqual(r.status_code, 200)
        self.assertIn("ForestGuard", r.text)

    def test_archivos_estaticos(self):

        for archivo in ("styles.css", "app.js"):

            r = self.client.get(f"/static/{archivo}")

            self.assertEqual(r.status_code, 200)

    def test_documentacion_api(self):

        r = self.client.get("/openapi.json")

        self.assertEqual(r.status_code, 200)
        self.assertIn("/api/riesgo", r.json()["paths"])
        self.assertIn("/api/impacto", r.json()["paths"])

    def test_health(self):

        r = self.client.get("/api/health")

        self.assertEqual(r.status_code, 200)

        self.assertIn(
            r.json()["estado"],
            ("disponible", "incompleto"),
        )

    def test_territorios(self):

        with patch(
            "src.api.datos_riesgo",
            return_value=self.riesgo,
        ):

            r = self.client.get("/api/territorios")

        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["total"], 1)
        self.assertEqual(
            r.json()["fecha_minima"],
            "2025-01-15",
        )

    def test_consulta_riesgo(self):

        with (
            patch(
                "src.api.datos_riesgo",
                return_value=self.riesgo,
            ),
            patch(
                "src.api.cargar_modelo",
                return_value=ModeloRiesgoSintetico(),
            ),
            patch(
                "src.api.cargar_metadata",
                return_value={"umbral": 0.05},
            ),
        ):

            r = self.client.get(
                "/api/riesgo",
                params=self.consulta,
            )

        self.assertEqual(r.status_code, 200)

        datos = r.json()

        self.assertAlmostEqual(
            datos["puntuacion_riesgo"], 0.1
        )

        self.assertTrue(datos["prioridad_experimental"])
        self.assertTrue(datos["incendio_registrado"])

    def test_consulta_impacto(self):

        modelos = {
            "hectareas": ModeloHectareasSintetico(),
            "afectacion": ModeloAfectacionSintetico(),
        }

        with (
            patch(
                "src.api.datos_impacto",
                return_value=self.impacto,
            ),
            patch(
                "src.api.cargar_modelo",
                side_effect=lambda nombre: modelos[nombre],
            ),
        ):

            r = self.client.get(
                "/api/impacto",
                params=self.consulta,
            )

        self.assertEqual(r.status_code, 200)

        resultado = r.json()["resultados"][0]

        self.assertEqual(
            resultado["hectareas_estimadas"], 2.5
        )

        self.assertEqual(
            resultado["nivel_estimado"], "Nivel 2"
        )

    def test_territorio_inexistente(self):

        with patch(
            "src.api.datos_riesgo",
            return_value=self.riesgo,
        ):

            r = self.client.get(
                "/api/riesgo",
                params={
                    **self.consulta,
                    "canton": "Inexistente",
                },
            )

        self.assertEqual(r.status_code, 404)

    def test_fecha_fuera_de_cobertura(self):

        for endpoint in ("riesgo", "impacto"):

            r = self.client.get(
                f"/api/{endpoint}",
                params={
                    **self.consulta,
                    "fecha": "2030-01-01",
                },
            )

            self.assertEqual(r.status_code, 422)

    def test_fecha_invalida(self):

        r = self.client.get(
            "/api/riesgo",
            params={
                **self.consulta,
                "fecha": "fecha-invalida",
            },
        )

        self.assertEqual(r.status_code, 422)

    def test_sin_incendios_registrados(self):

        with patch(
            "src.api.datos_impacto",
            return_value=self.impacto.iloc[0:0],
        ):

            r = self.client.get(
                "/api/impacto",
                params=self.consulta,
            )

        self.assertEqual(r.status_code, 404)

    def test_periodos_historicos(self):

        periodos = {
            2022: "Entrenamiento",
            2023: "Entrenamiento",
            2024: "Validacion",
            2025: "Evaluacion retrospectiva",
        }

        for anio, periodo in periodos.items():

            with self.subTest(anio=anio):

                fecha = f"{anio}-06-15"

                datos = self.riesgo.copy()

                datos["fecha"] = pd.Timestamp(fecha)

                with (
                    patch(
                        "src.api.datos_riesgo",
                        return_value=datos,
                    ),
                    patch(
                        "src.api.cargar_modelo",
                        return_value=ModeloRiesgoSintetico(),
                    ),
                    patch(
                        "src.api.cargar_metadata",
                        return_value={"umbral": 0.05},
                    ),
                ):

                    r = self.client.get(
                        "/api/riesgo",
                        params={
                            **self.consulta,
                            "fecha": fecha,
                        },
                    )

                self.assertEqual(r.status_code, 200)

                self.assertEqual(
                    r.json()["periodo_modelo"],
                    periodo,
                )


if __name__ == "__main__":
    unittest.main()
