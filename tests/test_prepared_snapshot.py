
"""Validacion opcional del dataset historico del issue #7, sin API ni entrenamiento."""
import unittest
from pathlib import Path

import pandas as pd


class PreparedSnapshotTest(unittest.TestCase):
    def test_snapshot_contract(self):
        path = (Path(__file__).resolve().parents[1] / "data" / "processed"
                / "forestguard_dataset_riesgo_2022_2025.csv")

        if not path.exists():
            self.skipTest(
                "Dataset historico no distribuido. "
                "Permisos y validacion independiente pendientes en issue #11."
            )

        self.assertTrue(path.is_file(), "La ruta historica no es un archivo.")

        df = pd.read_csv(path, parse_dates=["fecha"])
        self.assertEqual(df.shape, (273156, 13))
        self.assertEqual(set(df.columns), {
            "provincia", "canton", "latitud", "longitud", "fecha", "incendio",
            "temperatura_media", "humedad_media", "precipitacion", "viento_max",
            "año", "mes", "dia_semana",
        })
        self.assertFalse(df.isna().any().any())
        self.assertFalse(df.duplicated(["provincia", "canton", "fecha"]).any())
        self.assertEqual(df[["provincia", "canton"]].drop_duplicates().shape[0], 206)
        self.assertEqual(set(df["incendio"].unique()), {0, 1})
        self.assertEqual(int(df["incendio"].sum()), 7283)
        self.assertEqual(str(df["fecha"].min().date()), "2022-01-01")
        self.assertEqual(str(df["fecha"].max().date()), "2025-08-18")
        train = df[df["fecha"].dt.year < 2025]
        test = df[df["fecha"].dt.year == 2025]
        self.assertEqual((len(train), int(train["incendio"].sum())), (225776, 6956))
        self.assertEqual((len(test), int(test["incendio"].sum())), (47380, 327))


if __name__ == "__main__":
    unittest.main()
