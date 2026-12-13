"""Check versioned paths and contents before publishing the project."""

import hashlib
import json
import re
import subprocess
import sys
from pathlib import PurePosixPath


RESTRICTED = {".csv", ".joblib", ".pkl", ".pickle", ".parquet", ".xlsx",
              ".zip", ".7z", ".gz", ".pem", ".key", ".pfx"}
CHECKPOINT_NAME = re.compile(r"(?:arcgis|open-meteo)-[0-9a-f]{64}\.json")
SECRET = re.compile(
    r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----|"
    r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b|"
    r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})\b"
)


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Campo JSON duplicado")
    return fields


def invalid_constant(value):
    raise ValueError(f"Constante JSON inválida: {value}")


def is_checkpoint(document):
    # Reconoce también un checkpoint existente si se cambió su nombre.
    if not isinstance(document, dict) or document.keys() != {"data", "sha256"}:
        return False
    data = json.dumps(document["data"], ensure_ascii=True, sort_keys=True, allow_nan=False)
    return hashlib.sha256(data.encode("utf-8")).hexdigest() == document["sha256"]


def inspect_file(name, read):
    path = PurePosixPath(name.lower())
    is_env = path.name == ".env" or path.name.startswith(".env.")
    if (path.suffix in RESTRICTED
            or (is_env and path.name != ".env.example")
            or (path.parts[0] == "data" and {"raw", "processed"}.intersection(path.parts))
            or ".forestguard-checkpoints" in path.parts
            or (path.parts[0] == "models" and path.suffix != ".json")):
        return "archivo restringido"
    if CHECKPOINT_NAME.fullmatch(path.name):
        return "checkpoint de ForestGuard"
    try:
        raw = read()
    except (OSError, subprocess.CalledProcessError):
        return "archivo no inspeccionable"
    try:
        contents = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        if path.suffix == ".pdf" and raw.startswith(b"%PDF-"):
            return None
        return "codificación no inspeccionable"
    if SECRET.search(contents):
        return "patrón de credencial"
    if path.suffix not in {".json", ".ipynb"}:
        return None
    try:
        document = json.loads(contents, object_pairs_hook=unique_fields,
                              parse_constant=invalid_constant)
        if is_checkpoint(document):
            return "checkpoint de ForestGuard"
    except (ValueError, RecursionError):
        return "cuaderno inválido" if path.suffix == ".ipynb" else "JSON inválido"
    if path.suffix == ".json":
        return None
    if (not isinstance(document, dict)
            or not isinstance(document.get("cells"), list)
            or not isinstance(document.get("metadata", {}), dict)):
        return "cuaderno inválido"
    for cell in document["cells"]:
        if (not isinstance(cell, dict)
                or not isinstance(cell.get("metadata", {}), dict)
                or not isinstance(cell.get("outputs", []), list)
                or not isinstance(cell.get("attachments", {}), dict)):
            return "cuaderno inválido"
        if (cell.get("outputs") or cell.get("execution_count") is not None
                or cell.get("attachments") or cell.get("metadata", {}).get("widgets")):
            return "cuaderno con resultados o adjuntos"
    if document.get("metadata", {}).get("widgets"):
        return "cuaderno con estado de widgets"
    return None


def main():
    paths = subprocess.check_output(["git", "ls-files", "-z"]).decode("utf-8").split("\0")
    violations = []
    for name in filter(None, paths):
        reason = inspect_file(name, lambda: subprocess.check_output(["git", "show", ":" + name]))
        if reason:
            violations.append((name, reason))
    for name, reason in violations:
        print(f"{name!r}: {reason}")
    print(f"Archivos del índice: {len(paths) - 1}. Hallazgos: {len(violations)}.")
    return bool(violations)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="strict")
    sys.exit(main())
