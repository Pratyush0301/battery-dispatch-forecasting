"""Load and check the OPSD hourly time series for one market zone."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd

TZ = {"DK_1": "Europe/Copenhagen", "GB_GBN": "Europe/London"}


def sha256(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(chunk):
            h.update(block)
    return h.hexdigest()


def load_raw(path: Path, timestamp_col: str = "utc_timestamp") -> pd.DataFrame:
    return pd.read_csv(path, parse_dates=[timestamp_col], index_col=timestamp_col)


def zone_frame(raw: pd.DataFrame, zone: str, columns: dict[str, str]) -> pd.DataFrame:
    """Columns of one zone under short names (price, load_actual, ...); missing ones are dropped."""
    out = {}
    for short, suffix in columns.items():
        name = f"{zone}_{suffix}"
        if name in raw.columns:
            out[short] = raw[name]
    return pd.DataFrame(out)


def to_hourly_grid(df: pd.DataFrame) -> pd.DataFrame:
    """Reindex to a complete hourly UTC grid so that missing hours show up as NaN."""
    if df.index.has_duplicates:
        raise ValueError("duplicate timestamps")
    grid = pd.date_range(df.index.min(), df.index.max(), freq="h", tz=df.index.tz)
    return df.reindex(grid)


def gap_runs(s: pd.Series) -> pd.Series:
    """Length of each run of consecutive missing values."""
    miss = s.isna()
    run_id = (miss != miss.shift()).cumsum()
    return miss.groupby(run_id).sum()[miss.groupby(run_id).first()].astype(int)


def constant_runs(s: pd.Series, min_len: int = 6) -> int:
    """Number of runs of at least min_len identical consecutive values (stale-fill signal)."""
    s = s.dropna()
    run_id = (s != s.shift()).cumsum()
    sizes = s.groupby(run_id).size()
    return int((sizes >= min_len).sum())


def local_days(df: pd.DataFrame, tz: str) -> pd.DataFrame:
    """Add local calendar date and local hour; DST days have 23 or 25 hours."""
    local = df.index.tz_convert(tz)
    out = df.copy()
    out["local_date"] = local.date
    out["local_hour"] = local.hour
    return out
