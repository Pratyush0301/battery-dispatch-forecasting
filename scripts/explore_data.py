"""Milestone 2b: data understanding for the two markets. Writes reports/02_data_understanding.md."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from edp.config import load_config, resolve
from edp.data import TZ, constant_runs, gap_runs, load_raw, local_days, to_hourly_grid, zone_frame

cfg = load_config()
raw = load_raw(resolve(cfg["paths"]["raw_csv"]), cfg["data"]["timestamp_col"])
rep = resolve(cfg["paths"]["reports"])
(rep / "figures").mkdir(exist_ok=True)
sp = {k: [pd.Timestamp(d, tz="UTC") for d in v] for k, v in cfg["split"].items()}


def md(df, floatfmt=2):
    cols = [df.index.name or ""] + [str(c) for c in df.columns]
    rows = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for i, r in df.iterrows():
        cells = [f"{v:.{floatfmt}f}" if isinstance(v, float) else str(v) for v in r]
        rows.append("| " + " | ".join([str(i)] + cells) + " |")
    return "\n".join(rows)


out = ["# Data understanding", ""]
fig, axes = plt.subplots(2, 2, figsize=(11, 7))
for k, (role, zone) in enumerate(cfg["data"]["markets"].items()):
    z = to_hourly_grid(zone_frame(raw, zone, cfg["data"]["columns"]))
    z = z.loc[z["price"].first_valid_index() :]
    p = z["price"]
    out += [f"## {zone} ({role})", ""]
    gaps = gap_runs(p)
    out += [
        f"- Price span {p.index.min():%Y-%m-%d} to {p.index.max():%Y-%m-%d}: "
        f"{len(p):,} hours, **{int(p.isna().sum())} missing** "
        f"({len(gaps)} gaps, longest {int(gaps.max()) if len(gaps) else 0} h).",
        f"- Runs of 6+ identical consecutive prices: {constant_runs(p)}.",
    ]
    for c in ("load_actual", "load_forecast", "wind", "solar"):
        out.append(f"- `{c}`: {z[c].isna().sum()} missing hours" if c in z else f"- `{c}`: absent")
    yr = p.groupby(p.index.year).agg(
        mean="mean", std="std", min="min", p99=lambda s: s.quantile(0.99), max="max"
    )
    yr["neg_hours"] = p.lt(0).groupby(p.index.year).sum()
    yr.index.name = "year"
    out += ["", "Price by year (EUR/MWh for DK_1, GBP/MWh for GB_GBN):", "", md(yr, 1), ""]
    ld = local_days(z[["price"]].dropna(), TZ[zone])
    daily = ld.groupby("local_date")["price"].agg(["max", "min", "count"])
    full = daily[daily["count"] >= 23]
    spread = full["max"] - full["min"]
    spread.index = pd.to_datetime(spread.index)
    sy = spread.groupby(spread.index.year).agg(["mean", "median"])
    sy.columns = ["mean daily max-min", "median"]
    sy.index.name = "year"
    out += [
        f"Local days with 23-25 priced hours: {len(full)}; "
        f"days with fewer: {int((daily['count'] < 23).sum())}.",
        "",
        "Daily price spread (max minus min), the raw material of battery revenue:",
        "",
        md(sy, 1),
        "",
    ]
    # predictability
    a = p.dropna()
    lag = {h: a.corr(p.shift(h)) for h in (1, 24, 168)}
    out.append(
        "- Price autocorrelation at lag 1 h / 24 h / 168 h: "
        + " / ".join(f"{lag[h]:.2f}" for h in (1, 24, 168))
    )
    if {"load_actual", "load_forecast"} <= set(z.columns):
        e = (z["load_forecast"] - z["load_actual"]).dropna()
        mape = (e.abs() / z["load_actual"].reindex(e.index)).mean() * 100
        out.append(f"- TSO day-ahead load forecast: MAPE {mape:.1f}% against actual load.")
    if "wind" in z:
        out.append(
            f"- Correlation of price with same-hour wind generation: {p.corr(z['wind']):.2f}"
        )
    hr = ld.groupby("local_hour")["price"].mean()
    out += [""]
    ax = axes[0, k]
    p.resample("W").mean().plot(ax=ax, lw=0.8)
    ax.set_title(f"{zone}: weekly mean price")
    axes[1, k].plot(hr.index, hr.values)
    axes[1, k].set_title(f"{zone}: mean price by local hour")
    # split sizes
    out.append("Chronological split (UTC):")
    out.append("")
    for name, (a_, b_) in sp.items():
        sl = p[a_ : b_ + pd.Timedelta(hours=23)]
        out.append(f"- {name}: {a_:%Y-%m-%d} to {b_:%Y-%m-%d}, {sl.notna().sum():,} priced hours")
    out.append("")
fig.tight_layout()
fig.savefig(rep / "figures" / "02_prices.png", dpi=110)
(rep / "02_data_understanding.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out))
