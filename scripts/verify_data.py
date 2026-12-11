"""Milestone 2a: verify the OPSD file (checksum, shape, time grid)."""

import sys

from edp.config import load_config, resolve
from edp.data import load_raw, sha256

cfg = load_config()
path = resolve(cfg["paths"]["raw_csv"])
digest = sha256(path)
raw = load_raw(path, cfg["data"]["timestamp_col"])
ok_sha = digest == cfg["data"]["sha256"]
ok_rows = len(raw) == cfg["data"]["expected_hours"]
grid = raw.index.to_series().diff().dropna().value_counts()
lines = [
    "# Data verification",
    "",
    f"- File: `{path.name}`, {path.stat().st_size / 1e6:.1f} MB",
    f"- SHA-256: `{digest}` ({'matches config' if ok_sha else 'DOES NOT MATCH config'})",
    f"- Rows: {len(raw):,} ({'as expected' if ok_rows else 'UNEXPECTED'}), columns: {raw.shape[1]}",
    f"- Span (UTC): {raw.index.min()} to {raw.index.max()}",
    f"- Index step counts: {dict((str(k), int(v)) for k, v in grid.items())}",
    f"- Duplicate timestamps: {int(raw.index.has_duplicates)}",
]
out = resolve(cfg["paths"]["reports"]) / "01_data_verification.md"
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
sys.exit(0 if ok_sha and ok_rows else 1)
