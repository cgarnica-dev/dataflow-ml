"""Pruebas de paginación ArcGIS sin consultas a fuentes externas."""

import json
import unittest
from pathlib import Path
from unittest.mock import Mock

import pandas as pd


REPO = Path(__file__).resolve().parents[1]
NOTEBOOK = (
    REPO / "notebooks" / "Big Data"
    / "01_extraccion_datos.ipynb"
)

URL = "https://example.com/FeatureServer/0/query"


class TestExtraction(unittest.TestCase):

    def setUp(self):
        nb = json.loads(NOTEBOOK.read_text(encoding="utf-8"))

        self.requests = Mock()

        ns = {
            "pd": pd,
            "requests": self.requests
        }

        exec("".join(nb["cells"][6]["source"]), ns)

        self.descargar = ns["descargar_arcgis"]

        self.metadata = {
            "maxRecordCount": 2,
            "objectIdField": "fid",
            "advancedQueryCapabilities": {
                "supportsPagination": True,
                "supportsOrderBy": True
            }
        }

    def respuesta(self, datos):
        respuesta = Mock()
        respuesta.json.return_value = datos
        return respuesta

    def pagina(self, ids):
        return {
            "features": [
                {"attributes": {"fid": i}}
                for i in ids
            ]
        }

    def configurar(self, *datos):
        self.requests.get.side_effect = [
            self.respuesta(d) for d in datos
        ]

    def test_paginacion_completa(self):
        self.configurar(
            self.metadata,
            {"count": 5},
            self.pagina([1, 2]),
            self.pagina([3, 4]),
            self.pagina([5]),
            {"count": 5}
        )

        df = self.descargar(URL, page_size=2000)

        self.assertEqual(df["fid"].tolist(), [1, 2, 3, 4, 5])

        llamadas = self.requests.get.call_args_list[2:5]

        self.assertEqual(
            [c.kwargs["params"]["resultOffset"] for c in llamadas],
            [0, 2, 4]
        )

        for llamada in llamadas:
            params = llamada.kwargs["params"]
            self.assertEqual(params["resultRecordCount"], 2)
            self.assertEqual(params["orderByFields"], "fid ASC")

    def test_pagina_parcial(self):
        self.configurar(
            self.metadata,
            {"count": 3},
            self.pagina([1]),
            self.pagina([2, 3]),
            {"count": 3}
        )

        df = self.descargar(URL)

        self.assertEqual(df["fid"].tolist(), [1, 2, 3])

    def test_identificadores_duplicados(self):
        self.configurar(
            self.metadata,
            {"count": 4},
            self.pagina([1, 2]),
            self.pagina([2, 3])
        )

        with self.assertRaisesRegex(ValueError, "duplicado"):
            self.descargar(URL)

    def test_descarga_incompleta(self):
        self.configurar(
            self.metadata,
            {"count": 4},
            self.pagina([1, 2]),
            self.pagina([])
        )

        with self.assertRaisesRegex(RuntimeError, "incompleta"):
            self.descargar(URL)

    def test_orden_incorrecto(self):
        self.configurar(
            self.metadata,
            {"count": 2},
            self.pagina([2, 1])
        )

        with self.assertRaisesRegex(ValueError, "Orden"):
            self.descargar(URL)

    def test_cambio_de_conteo(self):
        self.configurar(
            self.metadata,
            {"count": 2},
            self.pagina([1, 2]),
            {"count": 3}
        )

        with self.assertRaisesRegex(RuntimeError, "cambió"):
            self.descargar(URL)

    def test_error_arcgis(self):
        self.configurar(
            self.metadata,
            {"error": {"message": "Error simulado"}}
        )

        with self.assertRaises(RuntimeError):
            self.descargar(URL)

    def test_sin_identificador(self):
        self.configurar(
            self.metadata,
            {"count": 1},
            {"features": [{"attributes": {"otro": 1}}]}
        )

        with self.assertRaisesRegex(ValueError, "Object ID"):
            self.descargar(URL)


if __name__ == "__main__":
    unittest.main()
