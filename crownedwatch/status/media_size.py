import os
import time

from ..config import MEDIA

REFRESH = 60  # seconds

_cache = {"at": 0.0, "sizes": {}}


def walk(root) -> int:
    total = 0

    for folder, _, files in os.walk(root):
        for name in files:
            try:
                total += os.path.getsize(os.path.join(folder, name))
            except OSError:
                pass

    return total


def sizes() -> dict[int, int]:
    if time.time() - _cache["at"] > REFRESH: # since it's expensive, do it once in a while
        folders = [entry for entry in os.scandir(MEDIA) if entry.is_dir() and entry.name.isdigit()] if MEDIA.is_dir() else []
        _cache.update(at=time.time(), sizes={int(entry.name): walk(entry.path) for entry in folders})

    return _cache["sizes"]


def media_bytes() -> int:
    return sum(sizes().values())
