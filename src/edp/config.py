"""Load the project config; paths resolve relative to the project root."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(os.environ.get("EDP_ROOT", Path(__file__).resolve().parents[2]))


def load_config(path: str | Path | None = None) -> dict[str, Any]:
    with open(Path(path) if path else ROOT / "config" / "config.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def resolve(rel: str | Path) -> Path:
    p = Path(rel)
    return p if p.is_absolute() else ROOT / p
