import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime

import numpy as np
import pandas as pd
import requests

from scripts.check_publication import inspect_file
from src.api_recovery import Checkpoint, get_json, retry_delay
from src.secure_backup import backup, restore


REPO = Path(__file__).resolve().parents[1]


def response(status, payload=None, retry_after=None):
    result = requests.Response()
    result.status_code = status
    result._content = json.dumps(payload).encode()
    if retry_after is not None:
        result.headers["Retry-After"] = retry_after
    return result


def notebook_cell(prefix, index):
    folder = REPO / "notebooks" / "Big Data"
    notebook = json.loads(next(folder.glob(prefix + "*.ipynb")).read_text(encoding="utf-8"))
    return "".join(notebook["cells"][index]["source"])


class SecurityControls(unittest.TestCase):
    def test_publication_blocks_nested_exports_preserving_examples(self):
        for path in ("nested/events.CSV", "reports/a.xlsx", "models/model.pkl",
                     "data/raw/session.json", "docs/.env.production"):
            with self.subTest(path=path):
                self.assertEqual(inspect_file(path, lambda: b""), "archivo restringido")
        self.assertIsNone(inspect_file("docs/.env.example", lambda: b"KEY=replace"))
        self.assertIsNone(inspect_file("models/model-metadata.json", lambda: b"{}"))

    def test_publication_blocks_credentials_and_notebook_outputs(self):
        key = ("-----BEGIN " + "PRIVATE KEY-----").encode()
        self.assertEqual(inspect_file("a.txt", lambda: key), "patrón de credencial")
        notebook = lambda: b'{"cells":[{"outputs":[{"text":"fictitious"}]}]}'
        self.assertEqual(inspect_file("a.ipynb", notebook), "cuaderno con resultados o adjuntos")
        self.assertIsNone(inspect_file("a.ipynb", lambda: b'{"cells":[{"outputs":[]}]}'))

    def test_publication_rejects_invalid_notebook_encoding(self):
        self.assertEqual(inspect_file("bad.IPYNB", lambda: bytes([255])),
                         "codificación no inspeccionable")
        self.assertIsNone(inspect_file("docs/report.pdf", lambda: b"%PDF-1.7\xff"))

    def test_publication_rejects_malformed_or_ambiguous_notebook_json(self):
        for content in (b'{"cells":[', b'{"cells":{}}', b'{"cells":[null]}',
                        b'{"cells":[{"outputs":[],"outputs":[]}]}',
                        b'{"cells":[],"metadata":{"value":NaN}}'):
            with self.subTest(content=content):
                self.assertEqual(inspect_file("bad.ipynb", lambda: content), "cuaderno inválido")
        self.assertEqual(inspect_file("bad.json", lambda: b"{"), "JSON inválido")
        self.assertIsNone(inspect_file("config.json", lambda: b'{"data":1,"sha256":"metadata"}'))

    def test_publication_rejects_generated_checkpoints_in_any_directory(self):
        with TemporaryDirectory() as folder:
            for provider in ("arcgis", "open-meteo"):
                with self.subTest(provider=provider):
                    point = Checkpoint(folder, provider, {"query": "synthetic"})
                    point.write({"records": [1, 2]})
                    for name in (f"exports/results/{point.path.name}", "other/renamed.json"):
                        self.assertEqual(inspect_file(name, point.path.read_bytes),
                                         "checkpoint de ForestGuard")
        self.assertIsNone(inspect_file("exports/arcgis-documentacion.json", lambda: b'{"guide":1}'))

    def test_publication_rejects_unreadable_input(self):
        def unreadable():
            raise OSError("fixture")

        self.assertEqual(inspect_file("asset.json", unreadable), "archivo no inspeccionable")

    def test_publication_rejects_restricted_files_in_a_temporary_index(self):
        with TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            git_dir = root / "fixture.git"
            # Bare para probar el índice sin tocar el checkout ni crear un worktree.
            env = {key: value for key, value in os.environ.items()
                   if key not in {"GIT_CONFIG_COUNT", "GIT_CONFIG_PARAMETERS"}
                   and not key.startswith(("GIT_CONFIG_KEY_", "GIT_CONFIG_VALUE_"))}
            env.update(GIT_DIR=str(git_dir), GIT_INDEX_FILE=str(root / "index"))
            init = subprocess.run(["git", "init", "--bare", "--template=", git_dir.name],
                                  cwd=root, env=env, capture_output=True, encoding="utf-8")
            self.assertEqual(init.returncode, 0, init.stderr)

            def git(*args, **kwargs):
                return subprocess.run(["git", *args], cwd=root, env=env, check=True,
                                      capture_output=True, **kwargs).stdout

            git("read-tree", "--empty")
            checkpoint = Checkpoint(root, "arcgis", ["synthetic"])
            checkpoint.write({"records": [1]})
            fixtures = {
                "exports/forced.CSV": b"campo\nficticio\n",
                f"exports/{checkpoint.path.name}": checkpoint.path.read_bytes(),
                "encoding.ipynb": bytes([255]),
                "json.ipynb": b'{"cells":[',
                ".env.example": b"KEY=example\n",
                "valid.ipynb": b'{"cells":[{"outputs":[]}]}',
            }
            for name, payload in fixtures.items():
                blob = git("hash-object", "-w", "--stdin", input=payload).decode().strip()
                git("update-index", "--add", "--cacheinfo", f"100644,{blob},{name}")
            env.pop("PYTHONIOENCODING", None)
            result = subprocess.run(
                [sys.executable, "-X", "utf8=0", str(REPO / "scripts/check_publication.py")],
                cwd=root, env=env, capture_output=True, encoding="utf-8",
            )
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn("Archivos del índice: 6. Hallazgos: 4.", result.stdout)
            for name in list(fixtures)[:4]:
                self.assertIn(name, result.stdout)
            self.assertNotIn(".env.example", result.stdout)
            self.assertNotIn("valid.ipynb", result.stdout)

    def test_clean_notebook_session_resolves_separate_code_and_data_roots(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            data_root = root / "datos"
            env = {**os.environ, "FORESTGUARD_ROOT": str(data_root), "FORESTGUARD_CODE_ROOT": str(REPO)}
            steps = (
                ("01", 2, 6),
                ("02", 2, None),
                ("04", 4, 14),
            )
            sources = tuple((prefix, notebook_cell(prefix, startup),
                             notebook_cell(prefix, imports) if imports is not None else None)
                            for prefix, startup, imports in steps)
            raw = "provincia\nDEMO\n"
            clean = "año,mes,dia,provincia,canton,latitud,longitud\n2025,1,1,DEMO,A,-1,-78\n"
            script = f"""from pathlib import Path
import pandas as pd
ns = {{"pd": pd, "display": lambda *_: None}}
for prefix, startup, imports in {sources!r}:
    exec(startup, ns)
    assert ns["ROOT"] == Path({str(data_root)!r}).resolve()
    assert ns["PROCESSED"] == ns["ROOT"] / "data" / "processed"
    if prefix == "01":
        for name in ("incendios_2022_2024_raw.csv", "incendios_2025_raw.csv"):
            (ns["RAW"] / name).write_text({raw!r}, encoding="utf-8")
    if prefix == "02":
        assert len(ns["df_hist"]) == 1 and len(ns["df_2025"]) == 1
        (ns["PROCESSED"] / "incendios_forestales_2022_2025_limpio.csv").write_text(
            {clean!r},
            encoding="utf-8",
        )
    if imports:
        ns["fecha_inicio"] = ns["fecha_fin"] = pd.Timestamp("2025-01-01")
        exec(imports, ns)
        from src import api_recovery, secure_backup
        for module in (api_recovery, secure_backup):
            assert Path(module.__file__).resolve().is_relative_to(Path({str(REPO)!r}).resolve())
"""
            result = subprocess.run([sys.executable, "-I", "-X", "utf8", "-c", script],
                                    cwd=root, env=env, capture_output=True, encoding="utf-8")
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_backup_restore_and_detect_tampering(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            original = root / "authorized.txt"
            original.write_text("contenido sintetico", encoding="utf-8")
            snapshot = root / "snapshot"
            backup(snapshot, [original])
            restore(snapshot, root / "restored")
            self.assertEqual(original.read_bytes(), (root / "restored" / original.name).read_bytes())
            manifest = json.loads((snapshot / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["files"][0]["size"], len(original.read_bytes()))
            (snapshot / original.name).write_text("alterado", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "manifiesto"):
                restore(snapshot, root / "invalid")
            self.assertFalse((root / "invalid").exists())
            with self.assertRaises(FileExistsError):
                restore(snapshot, root / "restored")

    def test_backup_rejects_paths_outside_snapshot(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "manifest.json").write_text('{"files":[{"name":"../external"}]}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Nombre"):
                restore(root, root / "restored")

    def test_retry_after_and_three_attempts(self):
        client, sleep = Mock(), Mock()
        client.get.side_effect = [response(429, retry_after="7"),
                                  requests.exceptions.Timeout(), response(200, {"ok": True})]
        self.assertEqual(get_json(client, "https://example.com", {}, sleep), {"ok": True})
        self.assertEqual(client.get.call_count, 3)
        self.assertTrue(all(call.kwargs["timeout"] == 60 for call in client.get.call_args_list))
        self.assertEqual([call.args[0] for call in sleep.call_args_list], [7, 2])
        date = format_datetime(datetime.now(timezone.utc) + timedelta(seconds=60), usegmt=True)
        self.assertGreater(retry_delay(date, 1), 50)

    def test_exhaustion_and_permanent_errors(self):
        for status, expected in ((503, 3), (401, 1), (403, 1), (429, 1)):
            with self.subTest(status=status):
                client, sleep = Mock(), Mock()
                client.get.return_value = response(status, retry_after="121" if status == 429 else None)
                with self.assertRaisesRegex(RuntimeError, str(status)):
                    get_json(client, "https://example.com", {}, sleep)
                self.assertEqual(client.get.call_count, expected)
                self.assertEqual(sleep.call_count, expected - 1)

    def test_checkpoint_rejects_modified_payload(self):
        with TemporaryDirectory() as folder:
            point = Checkpoint(folder, "arcgis", ["mock"])
            point.write({"offset": 4})
            self.assertEqual(point.read(None), {"offset": 4})
            original = point.path.read_text(encoding="utf-8")
            point.path.write_text(original.replace('"offset": 4', '"offset": 5'), encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "inválido"):
                point.read(None)

    def test_arcgis_resumes_from_validated_page(self):
        url = "https://example.com/FeatureServer/0/query"
        metadata = {"maxRecordCount": 2, "objectIdField": "fid",
                    "advancedQueryCapabilities": {"supportsPagination": True, "supportsOrderBy": True}}
        page = lambda *ids: {"features": [{"attributes": {"fid": i}} for i in ids]}
        with TemporaryDirectory() as folder:
            client = Mock()
            client.get.side_effect = [response(200, item) for item in (metadata, {"count": 4}, page(1, 2))]
            first = {"pd": pd, "requests": client}
            exec(notebook_cell("01", 6), first)
            with self.assertRaises(StopIteration):
                first["descargar_arcgis"](url, checkpoint_dir=folder)
            second = {"pd": pd, "requests": Mock()}
            second["requests"].get.side_effect = [response(200, item) for item in
                                                  (metadata, {"count": 4}, page(1, 2), page(3, 4), {"count": 4})]
            exec(notebook_cell("01", 6), second)
            self.assertEqual(second["descargar_arcgis"](url, checkpoint_dir=folder)["fid"].tolist(), [1, 2, 3, 4])
            offsets = [c.kwargs["params"]["resultOffset"] for c in second["requests"].get.call_args_list
                       if "resultOffset" in c.kwargs["params"]]
            self.assertEqual(offsets, [0, 2])
            self.assertEqual(list(Path(folder).glob("*.json")), [])

    def test_weather_reuses_only_complete_daily_series(self):
        location = {"latitud": 1, "longitud": 2, "provincia": "P", "canton": "C"}
        client = Mock()
        ns = {"pd": pd, "np": np, "requests": client, "fecha_inicio": pd.Timestamp("2025-01-01"),
              "fecha_fin": pd.Timestamp("2025-01-02")}
        exec(notebook_cell("04", 14), ns)
        keys = ("temperature_2m_mean", "relative_humidity_2m_mean", "precipitation_sum", "wind_speed_10m_max")
        payload = {**dict.fromkeys(keys, [1, 2]), "time": ["2025-01-01", "2025-01-01"]}
        with TemporaryDirectory() as folder:
            client.get.return_value = response(200, {"daily": payload})
            fetch = ns["obtener_clima"]
            with self.assertRaisesRegex(ValueError, "duplicada"):
                fetch(location, checkpoint_dir=folder)
            self.assertFalse(list(Path(folder).glob("*.json")))
            payload["time"][1] = "2025-01-02"
            client.get.return_value = response(200, {"daily": payload})
            result = fetch(location, checkpoint_dir=folder)
            client.reset_mock()
            self.assertTrue(result.equals(fetch(location, checkpoint_dir=folder)))
            client.get.assert_not_called()

    def test_arcgis_minimizes_request_and_retained_fields(self):
        client = Mock()
        metadata = {"maxRecordCount": 2, "objectIdField": "fid",
                    "fields": [{"name": name} for name in ("fid", "provincia", "contacto")],
                    "advancedQueryCapabilities": {"supportsPagination": True, "supportsOrderBy": True}}
        data = {"features": [{"attributes": {"fid": 1, "provincia": "P", "contacto": "ficticio"}}]}
        client.get.side_effect = [response(200, item) for item in
                                  (metadata, {"count": 1}, data, {"count": 1})]
        ns = {"pd": pd, "requests": client}
        exec(notebook_cell("01", 6), ns)
        result = ns["descargar_arcgis"]("https://example.com/query", allowed_fields=ns["CAMPOS_ANALISIS"])
        self.assertEqual(set(result.columns), {"fid", "provincia"})
        self.assertEqual(client.get.call_args_list[2].kwargs["params"]["outFields"], "provincia,fid")
