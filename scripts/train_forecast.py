"""Milestone 3: day-ahead price forecasts, evaluated on the tune period only (test is untouched)."""

import itertools
import json

import pandas as pd

from edp.config import load_config, resolve
from edp.data import TZ, load_raw, to_hourly_grid, zone_frame
from edp.features import FEATURES, build_dataset
from edp.forecast import NAIVE, fit_predict, fit_quantile, rolling_interval
from edp.metrics import block_bootstrap_ci, coverage, day_metrics, pinball

cfg = load_config()
fc = cfg["forecast"]
seed = cfg["seed"]
raw = load_raw(resolve(cfg["paths"]["raw_csv"]), cfg["data"]["timestamp_col"])
out_dir = resolve(cfg["paths"]["processed"])
out_dir.mkdir(parents=True, exist_ok=True)
report = []


def span(df, key):
    a, b = (pd.Timestamp(d, tz="UTC") for d in cfg["split"][key])
    return df[(df.index >= a) & (df.index < b + pd.Timedelta(days=1))]


def fmt(d):
    keys = ["mae", "rmse", "spread_captured", "hit_cheap", "hit_dear"]
    return " | ".join(f"{d[k]:.3f}" if k == "spread_captured" else f"{d[k]:.2f}" for k in keys)


for role, zone in cfg["data"]["markets"].items():
    z = to_hourly_grid(zone_frame(raw, zone, cfg["data"]["columns"]))
    z = z.loc[z["price"].first_valid_index() :]
    ds = build_dataset(z, TZ[zone])
    train, tune = span(ds, "train"), span(ds, "tune")
    ev = tune[tune["full_day"]].copy()
    k = fc["k_hours"]
    lines = [
        f"## {zone} ({role})",
        "",
        f"Tune period: {ev['local_date'].nunique()} complete days.",
        "",
    ]

    rows = {}
    for name, f in NAIVE.items():
        ev[name] = f(ev)
        rows[name] = day_metrics(ev, name, k)

    grid = []
    for nl, ne, dt in itertools.product(
        fc["grid"]["num_leaves"], fc["grid"]["n_estimators"], fc["grid"]["detrend"]
    ):
        params = {"num_leaves": nl, "n_estimators": ne, "detrend": dt}
        p50 = fit_predict(train, ev, params, [0.5], seed)["q50"]
        ev["tmp"] = p50
        grid.append({**params, "mae": day_metrics(ev, "tmp", k)["mae"]})
    grid = pd.DataFrame(grid).sort_values("mae")
    best = grid.iloc[0]
    params = {
        "num_leaves": int(best.num_leaves),
        "n_estimators": int(best.n_estimators),
        "detrend": bool(best.detrend),
    }

    q = fit_predict(train, ev, params, fc["quantiles"], seed)
    ev["lgbm_q50"] = q["q50"]
    rows["lgbm_q50"] = day_metrics(ev, "lgbm_q50", k)
    lines += [
        "| model | MAE | RMSE | spread captured | cheap-hour hit | dear-hour hit |",
        "|---|---|---|---|---|---|",
    ]
    lines += [f"| {n} | {fmt(r)} |" for n, r in rows.items()]
    lines += [
        "",
        "Spread captured = realised (dearest 4 h minus cheapest 4 h) of the forecast's picks, "
        "divided by the same for the true prices. 1.0 would be perfect foresight.",
        "",
    ]

    best_naive = min(NAIVE, key=lambda n: rows[n]["mae"])
    dd = (ev["price"] - ev[best_naive]).abs().groupby(ev["local_date"]).mean() - (
        ev["price"] - ev["lgbm_q50"]
    ).abs().groupby(ev["local_date"]).mean()
    m, lo, hi = block_bootstrap_ci(dd.to_numpy())
    lines += [
        f"MAE gain of LightGBM over {best_naive}: {m:.2f} "
        f"(95% CI {lo:.2f} to {hi:.2f}, 7-day blocks).",
        "",
    ]

    lines += [
        f"Chosen on tune MAE: {params}. Grid (all {len(grid)} configs):",
        "",
        "| leaves | trees | detrend | MAE |",
        "|---|---|---|---|",
    ]
    lines += [
        f"| {int(r.num_leaves)} | {int(r.n_estimators)} | {bool(r.detrend)} | {r.mae:.2f} |"
        for r in grid.itertuples()
    ]
    lines += [
        "",
        "The grid was scored on the same period, so the LightGBM row is slightly optimistic.",
        "",
    ]

    ev = ev.join(rolling_interval(ev, "lgbm_q50"))
    ok = ev["r10"].notna()
    cov_r = coverage(ev.loc[ok, "price"], ev.loc[ok, "r10"], ev.loc[ok, "r90"])
    cov_q = coverage(ev.loc[ok, "price"], q.loc[ev.index[ok], "q10"], q.loc[ev.index[ok], "q90"])
    mean_w = float((ev.loc[ok, "r90"] - ev.loc[ok, "r10"]).mean())
    lines += [
        f"Same days after the 20-day warm-up: raw quantile model covers {cov_q:.1%}; "
        f"rolling-error interval (last 90 days of own errors) covers **{cov_r:.1%}** "
        f"with mean width {mean_w:.1f}.",
        "",
    ]
    pin = {
        f"q{int(t * 100):02d}": pinball(ev["price"], q[f"q{int(t * 100):02d}"], t)
        for t in fc["quantiles"]
    }
    cov = coverage(ev["price"], q["q10"], q["q90"])
    lines += [f"Pinball loss: {pin}. Nominal 80% interval (q10-q90) covers **{cov:.1%}**.", ""]
    hrs = ev.assign(ae=(ev["price"] - ev["lgbm_q50"]).abs()).groupby("hour")["ae"].mean()
    lines += [
        f"MAE by local hour: worst hour {int(hrs.idxmax())} ({hrs.max():.1f}), "
        f"best hour {int(hrs.idxmin())} ({hrs.min():.1f}).",
        "",
    ]
    model = fit_quantile(train, 0.5, params, seed)
    imp = pd.Series(model.booster_.feature_importance("gain"), index=FEATURES)
    imp = (imp / imp.sum()).sort_values(ascending=False)
    lines += [
        "Top features by gain (median model): "
        + ", ".join(f"{n} {v:.0%}" for n, v in imp.head(6).items()),
        "",
    ]

    ev[["price", "local_date", "hour", *NAIVE, "lgbm_q50", "r10", "r90"]].join(
        q[["q10", "q90"]]
    ).to_parquet(out_dir / f"forecast_tune_{zone}.parquet")
    (out_dir / f"chosen_{zone}.json").write_text(json.dumps(params), encoding="utf-8")
    report.extend(lines)

text = (
    "# Forecast results on the tune period (2018-2019, models trained on 2015-2017)\n\n"
    + "\n".join(report)
)
(resolve(cfg["paths"]["reports"]) / "03_forecast_tune.md").write_text(text + "\n", encoding="utf-8")
print(text)
