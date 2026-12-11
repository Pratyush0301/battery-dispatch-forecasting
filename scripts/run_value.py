"""Milestone 5: what a forecast is worth, on the tune period only (test untouched).

A: restore forecast amplitude (scale chosen on one year, scored on the other)
B: revenue against forecast noise (true prices plus noise)
C: risk-aware plans from the rolling intervals
D: battery duration, efficiency and cycle-cost sensitivities
"""

from dataclasses import replace

import numpy as np
import pandas as pd

from edp.config import load_config, resolve
from edp.dispatch import Battery, revenue_series
from edp.metrics import block_bootstrap_ci
from edp.planning import risk_adjusted, scale_amplitude

cfg = load_config()
V = cfg["value"]
B = cfg["battery"]
bat = Battery(
    **{k: B[k] for k in ("power_mw", "energy_mwh", "eta_round_trip", "soc0_frac", "cycle_cost")}
)
proc = resolve(cfg["paths"]["processed"])
seed = cfg["seed"]
rep = ["# What a forecast is worth (tune period 2018-2019; test untouched)", ""]


def same(col):
    return lambda day: (day[col], day[col])


def ci(x):
    m, lo, hi = block_bootstrap_ci(np.asarray(x, float))
    return f"{m:+.1f} (95% CI {lo:+.1f} to {hi:+.1f})"


for role, zone in cfg["data"]["markets"].items():
    cur = "EUR" if zone.startswith("DK") else "GBP"
    ev = pd.read_parquet(proc / f"forecast_tune_{zone}.parquet")
    ev = ev.dropna(subset=["lgbm_q50", "naive_mean_24_168", "r10", "r90"])
    ev = ev[ev.groupby("local_date")["price"].transform("count") == 24].copy()
    days = ev["local_date"].nunique()
    year = pd.to_datetime(ev["local_date"]).dt.year
    rep += [f"## {zone} ({role}): {days} days, {cur} per MW per day", ""]
    perfect = revenue_series(ev, same("price"), bat)
    naive = revenue_series(ev, same("naive_mean_24_168"), bat)
    plain = revenue_series(ev, same("lgbm_q50"), bat)
    rep += [
        f"Reference: perfect foresight {perfect.mean():.1f}, LP on best naive {naive.mean():.1f}, "
        f"LP on LightGBM median {plain.mean():.1f}.",
        "",
    ]

    # A: amplitude
    res = {}
    for a in V["amplitude_grid"]:
        ev["scaled"] = scale_amplitude(ev, "lgbm_q50", a)
        res[a] = revenue_series(ev, same("scaled"), bat)
    tab = pd.DataFrame(res)
    tab.index = pd.to_datetime(tab.index)
    by_year = tab.groupby(tab.index.year).mean()
    rep += [
        "### A. Restoring the forecast amplitude",
        "",
        "Planning price = day mean + a x (forecast - day mean). Mean daily revenue:",
        "",
        "| a | " + " | ".join(str(y) for y in by_year.index) + " | both years |",
        "|---|" + "---|" * (len(by_year) + 1),
    ]
    for a in V["amplitude_grid"]:
        rep.append(
            f"| {a} | "
            + " | ".join(f"{by_year.loc[y, a]:.1f}" for y in by_year.index)
            + f" | {tab[a].mean():.1f} |"
        )
    yrs = list(by_year.index)
    out_of_year = []
    for sel, scr in ((yrs[0], yrs[1]), (yrs[1], yrs[0])):
        a_star = by_year.loc[sel].idxmax()
        out_of_year.append(
            f"a chosen on {sel} = {a_star}, scored on {scr}: {by_year.loc[scr, a_star]:.1f} "
            f"(unscaled {by_year.loc[scr, 1.0]:.1f})"
        )
    rep += ["", "Out-of-year check: " + "; ".join(out_of_year) + ".", ""]
    a_best = float(tab.mean().idxmax())
    rep += [
        f"Best over both years: a = {a_best}. Gain over unscaled median: "
        f"{ci((tab[a_best] - tab[1.0]).values)} per day; "
        f"over LP on best naive: {ci(tab[a_best].values - naive.values)}.",
        "",
    ]
    ev["lgbm_scaled"] = scale_amplitude(ev, "lgbm_q50", a_best)
    scaled = revenue_series(ev, same("lgbm_scaled"), bat)

    # B: noise
    rng = np.random.default_rng(seed)
    rep += [
        "### B. Revenue against forecast noise",
        "",
        "Plan on true price + Gaussian noise (iid per hour), mean of "
        f"{V['noise_seeds']} seeds. MAE here is the mean absolute noise.",
        "",
        "| noise sd | plan MAE | revenue/day | share of perfect |",
        "|---|---|---|---|",
    ]
    for sg in V["noise_sigmas"]:
        revs, maes = [], []
        for _ in range(V["noise_seeds"]):
            ev["noisy"] = ev["price"] + rng.normal(0, sg, len(ev))
            maes.append((ev["noisy"] - ev["price"]).abs().mean())
            revs.append(revenue_series(ev, same("noisy"), bat).mean())
        rep.append(
            f"| {sg} | {np.mean(maes):.1f} | {np.mean(revs):.1f} "
            f"| {np.mean(revs) / perfect.mean():.1%} |"
        )

    def mae(c, ev=ev):
        return float((ev[c] - ev["price"]).abs().mean())

    rep += [
        "",
        f"For comparison, real forecasts: LightGBM median MAE {mae('lgbm_q50'):.1f} "
        f"-> {plain.mean():.1f}; "
        f"best naive MAE {mae('naive_mean_24_168'):.1f} -> {naive.mean():.1f}; "
        f"scaled LightGBM MAE {mae('lgbm_scaled'):.1f} -> {scaled.mean():.1f}.",
        "",
    ]

    # C: risk-aware
    rep += [
        "### C. Risk-aware plans (buy at a high, sell at a low estimate)",
        "",
        "Plans on the scaled median. Risk columns describe daily revenue on realised prices.",
        "",
        "| lambda | mean/day | 5th percentile day | days with a loss | sd of daily revenue |",
        "|---|---|---|---|---|",
    ]
    for lam in V["risk_lambdas"]:

        def planner(day, lam=lam):
            return risk_adjusted(day, day["lgbm_scaled"], lam)

        r = revenue_series(ev, planner, bat)
        rep.append(
            f"| {lam} | {r.mean():.1f} | {r.quantile(0.05):.1f} "
            f"| {(r < 0).mean():.1%} | {r.std():.1f} |"
        )
    rep.append("")

    # D: sensitivities
    rep += [
        "### D. Battery sensitivities (plan on the scaled LightGBM forecast)",
        "",
    ]
    sens = ["| setting | revenue/day | perfect | share |", "|---|---|---|---|"]
    variants = [
        (f"{h} h duration", replace(bat, energy_mwh=float(h) * bat.power_mw))
        for h in V["durations_h"]
    ]
    variants += [(f"efficiency {e}", replace(bat, eta_round_trip=e)) for e in V["efficiencies"]]
    variants += [(f"cycle cost {c}", replace(bat, cycle_cost=float(c))) for c in V["cycle_costs"]]
    for label, bb in variants:
        r = revenue_series(ev, same("lgbm_scaled"), bb).mean()
        pf = revenue_series(ev, same("price"), bb).mean()
        sens.append(f"| {label} | {r:.1f} | {pf:.1f} | {r / pf:.1%} |")
    rep += [*sens, ""]
    # E: regret vs error
    day_mae = (ev["lgbm_scaled"] - ev["price"]).abs().groupby(ev["local_date"]).mean()
    regret = perfect - scaled
    rep += [
        f"Rank correlation between a day's forecast MAE and its regret "
        f"(perfect minus scaled plan): "
        f"{day_mae.corr(regret.set_axis(day_mae.index), method='spearman'):.2f}.",
        "",
    ]
    pd.DataFrame({"perfect": perfect, "naive": naive, "plain": plain, "scaled": scaled}).to_parquet(
        proc / f"value_tune_{zone}.parquet"
    )
    (proc / f"best_amplitude_{zone}.txt").write_text(str(a_best), encoding="utf-8")

text = "\n".join(rep)
(resolve(cfg["paths"]["reports"]) / "05_value_of_forecast.md").write_text(
    text + "\n", encoding="utf-8"
)
print(text)
