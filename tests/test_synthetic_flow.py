"""Integración reproducible con datos ficticios, sin API ni datos históricos."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import pandas as pd

from test_dataset_connection import execute_cell, BD, ML, CLEAN, RISK


class SyntheticFlowTest(unittest.TestCase):
    def test_full_cached_flow(self):
        locations = {
            "DEMO_A": (-1.0, -78.0),
            "DEMO_B": (-2.0, -79.0),
        }

        events = [
            ("DEMO_A", "2024-12-29"),
            ("DEMO_A", "2024-12-29"),
            ("DEMO_B", "2024-12-31"),
            ("DEMO_A", "2025-01-02"),
            ("DEMO_B", "2025-01-03"),
        ]

        dates = pd.date_range("2024-12-29", "2025-01-03")
        keys = ["provincia", "canton", "fecha"]

        weather_map = {
            "temperature_2m_mean": "temperatura_media",
            "relative_humidity_2m_mean": "humedad_media",
            "precipitation_sum": "precipitacion",
            "wind_speed_10m_max": "viento_max",
        }

        with TemporaryDirectory() as tmp, patch.dict(
            os.environ, {"FORESTGUARD_ROOT": tmp}
        ):
            processed = Path(tmp) / "data" / "processed"
            processed.mkdir(parents=True)

            clean = []
            for canton, day in events:
                date = pd.Timestamp(day)
                lat, lon = locations[canton]

                clean.append(dict(
                    provincia="PROVINCIA_DEMO",
                    canton=canton,
                    latitud=lat,
                    longitud=lon,
                    año=date.year,
                    mes=date.month,
                    dia=date.day,
                ))

            pd.DataFrame(clean).to_csv(
                processed / CLEAN, index=False
            )

            rows = []
            for i, (canton, (lat, lon)) in enumerate(locations.items()):
                for j, date in enumerate(dates):
                    rows.append(dict(
                        provincia="PROVINCIA_DEMO",
                        canton=canton,
                        time=date.strftime("%Y-%m-%d"),
                        latitud_consulta=lat,
                        longitud_consulta=lon,
                        temperature_2m_mean=20 + i + j,
                        relative_humidity_2m_mean=50 + j,
                        precipitation_sum=i + j,
                        wind_speed_10m_max=5 + i,
                    ))

            cache = pd.DataFrame(rows)

            cache.to_csv(
                processed / "clima_cantones_2024-12-29_2025-01-03.csv",
                index=False,
            )

            def no_api(*args, **kwargs):
                raise AssertionError("La API no debe consultarse.")

            print("\n=== DEMOSTRACION SINTETICA: DATOS FICTICIOS ===")

            ns = {
                "pd": pd,
                "display": lambda *_: None,
                "obtener_clima": no_api,
            }

            for index in (4, 6, 8, 10, 12, 16, 18, 20, 26):
                execute_cell(BD, index, ns)

            risk = ns["df_riesgo"]

            self.assertEqual(risk.shape, (12, 13))
            self.assertFalse(risk.isna().any().any())
            self.assertFalse(risk.duplicated(keys).any())

            self.assertEqual(
                risk[["provincia", "canton"]].drop_duplicates().shape[0],
                2
            )

            self.assertEqual(int(risk["incendio"].sum()), 4)

            actual = set(zip(
                risk.loc[risk.incendio == 1, "canton"],
                risk.loc[risk.incendio == 1, "fecha"].dt.strftime("%Y-%m-%d")
            ))

            self.assertEqual(actual, set(events))

            expected = cache.rename(
                columns={"time": "fecha", **weather_map}
            )

            expected["fecha"] = pd.to_datetime(expected["fecha"])
            columns = keys + list(weather_map.values())

            pd.testing.assert_frame_equal(
                risk[columns].sort_values(keys).reset_index(drop=True),
                expected[columns].sort_values(keys).reset_index(drop=True),
                check_dtype=False,
            )

            ml = {"pd": pd, "display": lambda *_: None}

            for index in (4, 6, 8):
                execute_cell(ML, index, ml)

            pd.testing.assert_frame_equal(
                ml["df"], risk, check_dtype=False
            )

            self.assertTrue((processed / RISK).is_file())

            for split in ("train", "test"):
                self.assertEqual(
                    ml[f"X_{split}"].shape, (6, 10)
                )
                self.assertEqual(
                    ml[f"y_{split}"].value_counts().to_dict(),
                    {0: 4, 1: 2}
                )

            print("BD 04 -> ML 06: OK; 12 filas, 2 cantones, 4 positivos.")
            print("Clima completo, sin duplicados, sin API y sin entrenamiento.")


if __name__ == "__main__":
    unittest.main()
