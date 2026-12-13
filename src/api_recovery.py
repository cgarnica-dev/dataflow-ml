"""Bounded HTTP retries and private, atomic checkpoints for notebooks."""

import hashlib
import json
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from tempfile import NamedTemporaryFile

from requests import exceptions


def retry_delay(value, fallback):
    if not value:
        return fallback
    if value.isdecimal():
        return max(fallback, int(value))
    try:
        retry_at = parsedate_to_datetime(value)
        return max(fallback, (retry_at - datetime.now(timezone.utc)).total_seconds())
    except (TypeError, ValueError, OverflowError):
        return fallback


def get_json(client, endpoint, params, sleep=time.sleep):
    for attempt in range(3):
        delay = 2 ** attempt
        try:
            response = client.get(endpoint, params=params, timeout=60)
            response.raise_for_status()
        except (exceptions.Timeout, exceptions.ConnectionError):
            message = "Tiempo de espera agotado o conexión interrumpida."
        except exceptions.HTTPError as error:
            status = error.response.status_code if error.response is not None else None
            message = f"Consulta rechazada (HTTP {status})."
            if status not in {429, 500, 502, 503, 504}:
                raise RuntimeError(message) from None
            delay = retry_delay(error.response.headers.get("Retry-After"), delay)
        else:
            try:
                return response.json()
            except ValueError:
                raise RuntimeError("El servicio devolvió JSON inválido.") from None
        if attempt == 2:
            raise RuntimeError(message) from None
        if delay > 120:
            raise RuntimeError(f"{message} Reintente más tarde según Retry-After.") from None
        sleep(delay)


def canonical(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, allow_nan=False)


class Checkpoint:
    def __init__(self, directory, provider, query):
        self.path = None
        if directory is not None:
            key = hashlib.sha256(canonical([1, provider, query]).encode()).hexdigest()
            self.path = Path(directory) / f"{provider}-{key}.json"

    def read(self, default):
        if self.path is None or not self.path.exists():
            return default
        try:
            envelope = json.loads(self.path.read_text(encoding="utf-8"))
            data = envelope["data"]
            if hashlib.sha256(canonical(data).encode()).hexdigest() != envelope["sha256"]:
                raise ValueError("hash inválido")
            return data
        except (KeyError, TypeError, ValueError):
            raise RuntimeError("Checkpoint inválido. Aísle la copia y reinicie la consulta.") from None

    def write(self, data):
        if self.path is None:
            return
        contents = canonical({"data": data, "sha256": hashlib.sha256(canonical(data).encode()).hexdigest()})
        self.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            try:
                stream.write(contents)
                stream.close()
                temporary.replace(self.path)
            finally:
                temporary.unlink(missing_ok=True)

    def clear(self):
        if self.path is not None:
            self.path.unlink(missing_ok=True)
