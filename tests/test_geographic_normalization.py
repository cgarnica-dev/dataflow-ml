"""Pruebas de normalizacion geografica de BD 02."""

import ast
import json
import unittest
import unicodedata
from pathlib import Path

import pandas as pd


REPO = Path(__file__).resolve().parents[1]

NOTEBOOK = (
    REPO / "notebooks" / "Big Data"
    / "02_limpieza_transformacion.ipynb"
)


class TestGeographicNormalization(unittest.TestCase):

    def setUp(self):
        nb = json.loads(NOTEBOOK.read_text(encoding="utf-8"))

        arbol = ast.parse(
            "".join(nb["cells"][16]["source"])
        )

        nombres = {
            "normalizar_nombre_geografico",
            "normalizar_territorios"
        }

        funciones = [
            nodo for nodo in arbol.body
            if isinstance(nodo, ast.FunctionDef)
            and nodo.name in nombres
        ]

        self.assertEqual(len(funciones), 2)

        modulo = ast.Module(
            body=funciones,
            type_ignores=[]
        )

        ns = {
            "pd": pd,
            "unicodedata": unicodedata
        }

        exec(compile(modulo, str(NOTEBOOK), "exec"), ns)

        self.normalizar = ns["normalizar_nombre_geografico"]
        self.territorios = ns["normalizar_territorios"]

    def test_mayusculas_y_espacios(self):
        self.assertEqual(
            self.normalizar("  MORONA   SANTIAGO "),
            "Morona Santiago"
        )

    def test_conservar_tildes(self):
        self.assertEqual(
            self.normalizar("BOLÍVAR"),
            "Bolívar"
        )

        self.assertNotEqual(
            self.normalizar("Bolivar"),
            self.normalizar("Bolívar")
        )

    def test_unicode(self):
        self.assertEqual(
            self.normalizar("ＣＵＥＮＣＡ"),
            "Cuenca"
        )

    def test_idempotencia(self):
        valor = self.normalizar("  SAN MIGUEL  ")

        self.assertEqual(
            self.normalizar(valor),
            valor
        )

    def test_nombre_faltante(self):
        with self.assertRaises(ValueError):
            self.normalizar(pd.NA)

    def test_nombre_vacio(self):
        with self.assertRaises(ValueError):
            self.normalizar("   ")

    def test_esquema_incompleto(self):
        with self.assertRaises(ValueError):
            self.territorios(
                pd.DataFrame({"provincia": ["Azuay"]})
            )

    def test_conservacion_de_registros(self):
        original = pd.DataFrame({
            "provincia": ["AZUAY", " azuay "],
            "canton": ["CUENCA", "Cuenca"],
            "latitud": [-2.9, -2.8],
            "longitud": [-79.0, -78.9]
        })

        respaldo = original.copy(deep=True)
        resultado = self.territorios(original)

        self.assertEqual(len(resultado), 2)

        self.assertEqual(
            len(
                resultado[
                    ["provincia", "canton"]
                ].drop_duplicates()
            ),
            1
        )

        pd.testing.assert_frame_equal(original, respaldo)

        pd.testing.assert_frame_equal(
            resultado[["latitud", "longitud"]],
            original[["latitud", "longitud"]]
        )


if __name__ == "__main__":
    unittest.main()
