import unittest

import numpy as np
import pandas as pd

from src.features import (
    construir_caracteristicas,
    VARIABLES_PREDICTORAS,
    METEOROLOGICAS,
)


class TestFeatures(unittest.TestCase):

    def setUp(self):
        registros = []

        for canton, base in [
            ("Canton A", 10),
            ("Canton B", 20),
        ]:
            for i, fecha in enumerate(
                pd.date_range("2022-01-01", periods=60)
            ):
                registros.append({
                    "fecha": fecha,
                    "provincia": "Provincia ficticia",
                    "canton": canton,
                    "temperatura_media": base + i * 0.1,
                    "humedad_media": 70,
                    "precipitacion": float(i % 5 == 0),
                    "viento_max": 10 + i * 0.1,
                    "latitud": -1.0,
                    "longitud": -78.0,
                    "incendio": int(i % 10 == 0),
                })

        self.df = pd.DataFrame(registros)

    def test_dimensiones_y_calidad(self):
        resultado = construir_caracteristicas(self.df)

        self.assertEqual(len(resultado), 60)
        self.assertEqual(len(VARIABLES_PREDICTORAS), 20)

        self.assertFalse(
            resultado[VARIABLES_PREDICTORAS]
            .isna().any().any()
        )

        self.assertFalse(
            set(VARIABLES_PREDICTORAS).intersection(
                METEOROLOGICAS + ["incendio"]
            )
        )

    def test_ventanas_historicas(self):
        resultado = construir_caracteristicas(self.df)

        fila = resultado.iloc[0]

        historial = self.df.loc[
            self.df["canton"].eq(fila["canton"])
            & self.df["fecha"].lt(fila["fecha"])
        ].sort_values("fecha")

        self.assertAlmostEqual(
            fila["temperatura_lag1"],
            historial["temperatura_media"].iloc[-1]
        )

        self.assertAlmostEqual(
            fila["temperatura_media_7d"],
            historial["temperatura_media"].tail(7).mean()
        )

        self.assertAlmostEqual(
            fila["precipitacion_acum_30d"],
            historial["precipitacion"].tail(30).sum()
        )

        self.assertEqual(
            fila["dias_secos_consecutivos"], 4
        )

    def test_sin_fuga_temporal(self):
        original = construir_caracteristicas(self.df)

        fecha = pd.Timestamp("2022-02-10")

        alterado = self.df.copy()

        mask = alterado["fecha"].ge(fecha)

        alterado.loc[mask, "temperatura_media"] += 10
        alterado.loc[mask, "humedad_media"] = 30
        alterado.loc[mask, "precipitacion"] += 100
        alterado.loc[mask, "viento_max"] += 20

        nuevo = construir_caracteristicas(alterado)

        anteriores = original["fecha"].le(fecha)

        pd.testing.assert_frame_equal(
            original.loc[
                anteriores, VARIABLES_PREDICTORAS
            ],
            nuevo.loc[
                anteriores, VARIABLES_PREDICTORAS
            ],
        )

    def test_independencia_entre_cantones(self):
        original = construir_caracteristicas(self.df)

        alterado = self.df.copy()

        alterado.loc[
            alterado["canton"].eq("Canton A"),
            "temperatura_media"
        ] += 10

        nuevo = construir_caracteristicas(alterado)

        mask = original["canton"].eq("Canton B")

        pd.testing.assert_frame_equal(
            original.loc[mask, VARIABLES_PREDICTORAS],
            nuevo.loc[mask, VARIABLES_PREDICTORAS],
        )

    def test_rechazar_duplicados(self):
        duplicado = pd.concat(
            [self.df, self.df.iloc[[0]]],
            ignore_index=True
        )

        with self.assertRaises(ValueError):
            construir_caracteristicas(duplicado)

    def test_rechazar_discontinuidad(self):
        incompleto = self.df.drop(index=10)

        with self.assertRaises(ValueError):
            construir_caracteristicas(incompleto)

    def test_rechazar_humedad_invalida(self):
        invalido = self.df.copy()
        invalido.loc[0, "humedad_media"] = 120

        with self.assertRaises(ValueError):
            construir_caracteristicas(invalido)


if __name__ == "__main__":
    unittest.main()
