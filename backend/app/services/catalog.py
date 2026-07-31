from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _load_json(filename: str) -> list[dict[str, Any]]:
    with (DATA_DIR / filename).open("r", encoding="utf-8") as file:
        return json.load(file)


@lru_cache
def load_works() -> list[dict[str, Any]]:
    return _load_json("works.json")


@lru_cache
def load_music() -> list[dict[str, Any]]:
    return _load_json("music.json")
