"""Copy explicitly authorized files and verify their restoration."""

import argparse
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory


def describe(path):
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return {"name": path.name, "size": path.stat().st_size, "sha256": digest}


def transfer(destination, populate):
    destination = destination.resolve()
    if destination.exists():
        raise FileExistsError(destination)
    with TemporaryDirectory(dir=destination.parent) as work:
        output = Path(work) / "output"
        output.mkdir()
        populate(output)
        output.rename(destination)


def backup(destination, sources):
    names = [source.name.casefold() for source in sources]
    if "manifest.json" in names or len(names) != len(set(names)):
        raise ValueError("Se requieren nombres de archivo únicos.")

    def populate(output):
        for source in sources:
            if not source.is_file() or source.is_symlink():
                raise ValueError("Solo se admiten archivos regulares explícitos.")
            original = describe(source)
            shutil.copyfile(source, output / source.name)
            if describe(output / source.name) != original:
                raise ValueError("El origen cambió durante la copia.")
        manifest = {"created_utc": datetime.now(timezone.utc).isoformat(),
                    "files": [describe(output / source.name) for source in sources]}
        (output / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    transfer(destination, populate)


def restore(snapshot, destination):
    manifest = json.loads((snapshot / "manifest.json").read_text(encoding="utf-8"))

    def populate(output):
        seen = set()
        for item in manifest["files"]:
            name = item["name"]
            if (not name or name in {".", ".."} or any(c in name for c in "/\\:")
                    or name.casefold() in seen | {"manifest.json"}):
                raise ValueError("Nombre inválido o repetido en manifiesto.")
            seen.add(name.casefold())
            source = snapshot / name
            if not source.is_file() or source.is_symlink():
                raise ValueError("Copia de respaldo inválida.")
            shutil.copyfile(source, output / name)
            if describe(output / name) != item:
                raise ValueError("La copia restaurada no coincide con el manifiesto.")

    transfer(destination, populate)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    save = commands.add_parser("backup")
    save.add_argument("destination", type=Path)
    save.add_argument("sources", type=Path, nargs="+")
    load = commands.add_parser("restore")
    load.add_argument("snapshot", type=Path)
    load.add_argument("destination", type=Path)
    args = parser.parse_args()
    if args.command == "backup":
        backup(args.destination, args.sources)
    else:
        restore(args.snapshot, args.destination)
    print("Verificación SHA-256 completada.")


if __name__ == "__main__":
    main()
