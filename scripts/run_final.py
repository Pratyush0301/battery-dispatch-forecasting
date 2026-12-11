"""Milestone 6: final evaluation on Jan-Sep 2020, run once.

python scripts/run_final.py --dry-run   same code on Jul-Sep 2019 (inside the tune data); writes
                                        the frozen-settings file if it does not exist yet
python scripts/run_final.py             the real run: refuses without a frozen file, refuses if
                                        any setting changed since freezing, refuses to run twice
"""

import argparse
import datetime as dt
import json
import sys
from dataclasses import replace

import pandas as pd

from edp.config import load_config, resolve
from edp.data import TZ, load_raw, to_hourly_grid, zone_frame
from edp.dispatch import Battery, day_revenue, revenue_series, rule_day
from edp.features import build_dataset
from edp.forecast import NAIVE, fit_predict, rolling_interval
from edp.metrics import block_bootstrap_ci, coverage, day_metrics
from edp.planning import scale_amplitude

ap = argparse.ArgumentParser()
ap.add_argument("--dry-run", action="store_true")
dry = ap.parse_args().dry_run

cfg = load_config()
proc = resolve(cfg["paths"]["processed"])
F = cfg["final"]
bat = Battery(
    **{
        k: cfg["battery"][k]
        for k in ("power_mw", "energy_mwh", "eta_round_trip", "soc0_frac", "cycle_cost")
    }
)
K = cfg["battery"]["rule_k_hours"]
frozen_path, lock_path = resolve(F["frozen_file"]), resolve(F["lock_file"])

settings = {
    "split": cfg["split"],
    "battery": cfg["battery"],
    "forecast": cfg["forecast"],
    "markets": {
        zone: {
            "lgbm_params": json.loads((proc / f"chosen_{zone}.json").read_text()),
            "amplitude": float((proc / f"best_amplitude_{zone}.txt").read_text()),
        }
        for zone in cfg["data"]["markets"].values()
    },
    "expectations_from_tune": [
        "DK_1: LP on the naive average (yesterday, last week) earns more than LP on scaled "
        "LightGBM.",
        "GB_GBN: LP on LightGBM earns slightly more than LP on the naive average.",
        "Both: forecast-driven LPs earn clearly more than the simple rule; perfect foresight is "
        "far above.",
        "2020 prices are lower and more volatile than 2015-2019, so shares of perfect foresight "
        "may drop.",
    ],
}
if not frozen_path.exists():
    if not dry:
        sys.exit("No frozen settings file: run --dry-run first.")
    frozen_path.write_text(json.dumps(settings, indent=2, sort_keys=True), encoding="utf-8")
    print(f"Wrote {frozen_path.name}")
elif json.loads(frozen_path.read_text(encoding="utf-8")) != json.loads(json.dumps(settings)):
    sys.exit("Settings differ from the frozen file; the final run refuses to start.")

if not dry:
    if lock_path.exists():
        sys.exit(f"{lock_path.name} exists: the final run was already done. Not running again.")
    lock_path.write_text(
        f"final run started {dt.datetime.now():%Y-%m-%d %H:%M}\n", encoding="utf-8"
    )


def same(col):
    return lambda day: (day[col], day[col])


raw = load_raw(resolve(cfg["paths"]["raw_csv"]), cfg["data"]["timestamp_col"])
if dry:
    train_end = pd.Timestamp(F["dry_run_train_end"], tz="UTC")
    t0, t1 = (pd.Timestamp(d, tz="UTC") for d in F["dry_run_test"])
    label = "DRY RUN on 2019-07..09 (inside the tune data, not a result)"
else:
    train_end = pd.Timestamp(F["train_end"], tz="UTC")
    t0, t1 = (pd.Timestamp(d, tz="UTC") for d in cfg["split"]["test"])
    label = "FINAL: 2020-01 to 2020-09, models trained on 2015-2019"
t1 = t1 + pd.Timedelta(hours=23)
start = pd.Timestamp(cfg["split"]["train"][0], tz="UTC")
seed, q = cfg["seed"], cfg["forecast"]["quantiles"]
rep = [f"# Final evaluation: {label}", ""]

for role, zone in cfg["data"]["markets"].items():
    cur = "EUR" if zone.startswith("DK") else "GBP"
    z = to_hourly_grid(zone_frame(raw, zone, cfg["data"]["columns"]))
    z = z.loc[z["price"].first_valid_index() :]
    ds = build_dataset(z, TZ[zone])
    train = ds[(ds.index >= start) & (ds.index < train_end + pd.Timedelta(days=1))]
    ev = ds[(ds.index >= t0) & (ds.index <= t1) & ds["full_day"]].copy()
    ms = settings["markets"][zone]
    ev = ev.join(
        fit_predict(train, ev, ms["lgbm_params"], q, seed).rename(columns={"q50": "lgbm_q50"})
    )
    for name, f in NAIVE.items():
        ev[name] = f(ev)
    ev = ev.dropna(subset=["lgbm_q50", *NAIVE])
    ev = ev[ev.groupby("local_date")["price"].transform("count") == 24]
    ev["lgbm_scaled"] = scale_amplitude(ev, "lgbm_q50", ms["amplitude"])
    n_days = ev["local_date"].nunique()
    rep += [f"## {zone} ({role}): {n_days} complete days, {cur} per MW per day", ""]

    # forecasts
    rep += ["| forecast | MAE | RMSE | spread captured | cheap-hour hit | dear-hour hit |"]
    rep += ["|---|---|---|---|---|---|"]
    for col in (*NAIVE, "lgbm_q50", "lgbm_scaled"):
        m = day_metrics(ev, col, cfg["forecast"]["k_hours"])
        rep.append(
            f"| {col} | {m['mae']:.2f} | {m['rmse']:.2f} | {m['spread_captured']:.3f} "
            f"| {m['hit_cheap']:.2f} | {m['hit_dear']:.2f} |"
        )
    ri = rolling_interval(ev, "lgbm_q50")
    ok = ri["r10"].notna()
    cov = coverage(ev.loc[ok, "price"], ri.loc[ok, "r10"], ri.loc[ok, "r90"])
    rep += ["", f"Rolling 80% interval coverage after warm-up: {cov:.1%}.", ""]

    # dispatch
    rev = pd.DataFrame(
        {
            "perfect_foresight": revenue_series(ev, same("price"), bat),
            "lp_lgbm_scaled": revenue_series(ev, same("lgbm_scaled"), bat),
            "lp_lgbm_plain": revenue_series(ev, same("lgbm_q50"), bat),
            "lp_naive_mean_24_168": revenue_series(ev, same("naive_mean_24_168"), bat),
            "lp_naive_yesterday": revenue_series(ev, same("naive_yesterday"), bat),
        }
    )
    rule = {}
    for date, day in ev.groupby("local_date"):
        c, d = rule_day(day["naive_yesterday"].to_numpy(), bat, K)
        rule[date] = day_revenue(day["price"].to_numpy(), c, d, bat)
    rev["rule_yesterday"] = pd.Series(rule)
    rev["do_nothing"] = 0.0
    rev.index = pd.to_datetime(rev.index)
    perfect = rev["perfect_foresight"].mean()
    rep += ["| policy | mean/day | per year | share of perfect foresight |", "|---|---|---|---|"]
    for name in rev.columns:
        m = rev[name].mean()
        rep.append(f"| {name} | {m:.1f} | {m * 365:,.0f} | {m / perfect:.1%} |")
    rep.append("")

    def diff(a, b, label, rev=rev):
        m, lo, hi = block_bootstrap_ci((rev[a] - rev[b]).to_numpy())
        return (
            f"- {label}: {m:+.1f} per day ({m * 365:+,.0f} per year), 95% CI {lo:+.1f} to {hi:+.1f}"
        )

    rep += [
        diff("lp_lgbm_scaled", "rule_yesterday", "LP on scaled LightGBM minus simple rule"),
        diff(
            "lp_lgbm_scaled",
            "lp_naive_mean_24_168",
            "LP on scaled LightGBM minus LP on naive average",
        ),
        diff("lp_naive_mean_24_168", "rule_yesterday", "LP on naive average minus simple rule"),
        diff(
            "perfect_foresight", "lp_lgbm_scaled", "perfect foresight minus LP on scaled LightGBM"
        ),
        "",
    ]
    by_m = rev.groupby(rev.index.to_period("M"))[
        ["perfect_foresight", "lp_lgbm_scaled", "lp_naive_mean_24_168", "rule_yesterday"]
    ].mean()
    rep += ["Mean daily revenue by month:", "", "| month | " + " | ".join(by_m.columns) + " |"]
    rep += ["|---|" + "---|" * len(by_m.columns)]
    rep += [f"| {p} | " + " | ".join(f"{v:.1f}" for v in r) + " |" for p, r in by_m.iterrows()]
    lose = (rev["lp_lgbm_scaled"] < 0).mean()
    rep += ["", f"LP on scaled LightGBM loses money on {lose:.1%} of days.", ""]

    # sensitivities at frozen settings
    rep += [
        "Sensitivity of the scaled-LightGBM plan (frozen forecast, other battery settings):",
        "",
    ]
    rep += ["| setting | revenue/day | perfect | share |", "|---|---|---|---|"]
    V = cfg["value"]
    variants = [(f"{h} h duration", replace(bat, energy_mwh=float(h))) for h in V["durations_h"]]
    variants += [(f"efficiency {e}", replace(bat, eta_round_trip=e)) for e in V["efficiencies"]]
    variants += [(f"cycle cost {c}", replace(bat, cycle_cost=float(c))) for c in V["cycle_costs"]]
    for lab, bb in variants:
        r = revenue_series(ev, same("lgbm_scaled"), bb).mean()
        pf = revenue_series(ev, same("price"), bb).mean()
        rep.append(f"| {lab} | {r:.1f} | {pf:.1f} | {r / pf:.1%} |")
    rep += [""]
    rev.to_parquet(proc / f"final{'_dry' if dry else ''}_{zone}.parquet")

text = "\n".join(rep)
name = "06_final_results_dryrun.md" if dry else "06_final_results.md"
(resolve(cfg["paths"]["reports"]) / name).write_text(text + "\n", encoding="utf-8")
print(text)
