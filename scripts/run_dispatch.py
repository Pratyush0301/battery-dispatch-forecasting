"""Milestone 4: battery dispatch on the tune period (2018-2019), realised-price revenue.

Reads the tune forecasts written by train_forecast.py. The test period is not touched.
"""

import numpy as np
import pandas as pd

from edp.config import load_config, resolve
from edp.dispatch import Battery, day_revenue, rule_day, solve_day
from edp.metrics import block_bootstrap_ci

cfg = load_config()
bat = Battery(
    **{
        k: cfg["battery"][k]
        for k in ("power_mw", "energy_mwh", "eta_round_trip", "soc0_frac", "cycle_cost")
    }
)
K = cfg["battery"]["rule_k_hours"]
proc = resolve(cfg["paths"]["processed"])
PLAN = {  # policy -> column the schedule is planned on (None = true prices)
    "perfect_foresight": "price",
    "lp_lgbm": "lgbm_q50",
    "lp_naive_mean_24_168": "naive_mean_24_168",
    "lp_naive_yesterday": "naive_yesterday",
}
report = ["# Battery dispatch on the tune period (2018-2019)", ""]
report += [
    f"Battery: {bat.power_mw} MW / {bat.energy_mwh} MWh, round-trip efficiency "
    f"{bat.eta_round_trip}, starts and ends each day at {bat.soc0_frac:.0%}, cycle cost "
    f"{bat.cycle_cost} per MWh. Revenue is per MW of power per day, on realised prices; "
    "annual figures are daily means x 365. These are stated assumptions, not a real asset.",
    "",
]

for role, zone in cfg["data"]["markets"].items():
    cur = "EUR" if zone.startswith("DK") else "GBP"
    ev = pd.read_parquet(proc / f"forecast_tune_{zone}.parquet")
    cols = ["price", *[c for c in PLAN.values() if c != "price"]]
    ev = ev.dropna(subset=cols)
    ev = ev[ev.groupby("local_date")["price"].transform("count") == 24]
    rows = {}
    for date, day in ev.groupby("local_date"):
        y = day["price"].to_numpy()
        out = {}
        for name, col in PLAN.items():
            c, d = solve_day(day[col].to_numpy(), bat)
            out[name] = day_revenue(y, c, d, bat)
        c, d = rule_day(day["naive_yesterday"].to_numpy(), bat, K)
        out["rule_yesterday"] = day_revenue(y, c, d, bat)
        out["do_nothing"] = 0.0
        rows[date] = out
    rev = pd.DataFrame(rows).T
    rev.index = pd.to_datetime(rev.index)
    n = len(rev)
    perfect = rev["perfect_foresight"].mean()
    report += [f"## {zone} ({role}), {n} days, {cur} per MW per day", ""]
    report += ["| policy | mean/day | per year | share of perfect foresight |", "|---|---|---|---|"]
    for name in rev.columns:
        m = rev[name].mean()
        report.append(f"| {name} | {m:.1f} | {m * 365:,.0f} | {m / perfect:.1%} |")
    report.append("")

    def diff(a, b, label, rev=rev):
        m, lo, hi = block_bootstrap_ci((rev[a] - rev[b]).to_numpy())
        return (
            f"- {label}: {m:+.1f} per day ({m * 365:+,.0f} per year), 95% CI {lo:+.1f} to {hi:+.1f}"
        )

    report += [
        diff("lp_lgbm", "rule_yesterday", "LP on LightGBM forecast minus simple rule"),
        diff(
            "lp_lgbm",
            "lp_naive_mean_24_168",
            "LP on LightGBM forecast minus LP on best naive forecast",
        ),
        diff(
            "lp_naive_mean_24_168",
            "rule_yesterday",
            "LP on best naive forecast minus simple rule (value of the optimiser alone)",
        ),
        diff(
            "perfect_foresight",
            "lp_lgbm",
            "perfect foresight minus LP on LightGBM (value of the remaining forecast error)",
        ),
        "",
    ]
    by_year = rev.groupby(rev.index.year).mean().round(1)
    report += [
        "Mean daily revenue by year:",
        "",
        "| year | " + " | ".join(by_year.columns) + " |",
        "|---|" + "---|" * len(by_year.columns),
    ]
    for yr, r in by_year.iterrows():
        report.append(f"| {yr} | " + " | ".join(f"{v:.1f}" for v in r) + " |")
    pos = (rev["lp_lgbm"] > rev["rule_yesterday"]).mean()
    neg_days = int((rev["lp_lgbm"] < 0).sum())
    report += [
        "",
        f"LP on LightGBM beats the simple rule on {pos:.0%} of days; it loses money on "
        f"{neg_days} days ({neg_days / n:.0%}).",
        "",
    ]
    g = ev.groupby("local_date")
    shape = ["| series | mean daily max-min | mean discharge MWh/day |", "|---|---|---|"]
    for col in ("price", "lgbm_q50", "naive_mean_24_168"):
        spread = (g[col].max() - g[col].min()).mean()
        thr = np.mean([solve_day(day[col].to_numpy(), bat)[1].sum() for _, day in g])
        shape.append(f"| {col} | {spread:.1f} | {thr:.2f} |")
    report += ["Shape of the planning prices (why forecast accuracy and revenue can disagree):", ""]
    report += [*shape, ""]
    rev.to_parquet(proc / f"dispatch_tune_{zone}.parquet")

text = "\n".join(report)
(resolve(cfg["paths"]["reports"]) / "04_dispatch_tune.md").write_text(text + "\n", encoding="utf-8")
print(text)
