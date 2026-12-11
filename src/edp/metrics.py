"""Forecast and decision-oriented metrics, all computed per local day where it matters."""

from __future__ import annotations

import numpy as np
import pandas as pd


def mae(y, p):
    return float(np.nanmean(np.abs(y - p)))


def rmse(y, p):
    return float(np.sqrt(np.nanmean((y - p) ** 2)))


def pinball(y, q, tau: float) -> float:
    d = y - q
    return float(np.nanmean(np.maximum(tau * d, (tau - 1) * d)))


def coverage(y, lo, hi) -> float:
    ok = y.notna() & lo.notna() & hi.notna()
    return float(((y[ok] >= lo[ok]) & (y[ok] <= hi[ok])).mean())


def daily_spread_value(day: pd.DataFrame, k: int = 4) -> tuple[float, float]:
    """(realised spread of the forecast's k dearest minus k cheapest hours, true best spread)."""
    p = day["pred"].to_numpy()
    y = day["price"].to_numpy()
    order = np.argsort(p)
    got = y[order[-k:]].mean() - y[order[:k]].mean()
    best = np.sort(y)[-k:].mean() - np.sort(y)[:k].mean()
    return float(got), float(best)


def hit_rate(day: pd.DataFrame, k: int = 4) -> tuple[float, float]:
    """Share of the true k cheapest / dearest hours that the forecast also puts in its k."""
    p, y = day["pred"].to_numpy(), day["price"].to_numpy()
    cheap = len(set(np.argsort(p)[:k]) & set(np.argsort(y)[:k])) / k
    dear = len(set(np.argsort(p)[-k:]) & set(np.argsort(y)[-k:])) / k
    return cheap, dear


def day_metrics(df: pd.DataFrame, pred_col: str, k: int = 4) -> dict[str, float]:
    """df: complete days with columns price, local_date and pred_col."""
    d = df.rename(columns={pred_col: "pred"})
    d = d.dropna(subset=["pred", "price"])
    d = d[d.groupby("local_date")["price"].transform("count") == 24]
    got, best, ch, dh = [], [], [], []
    for _, day in d.groupby("local_date"):
        if len(day) != 24:
            continue
        g, b = daily_spread_value(day, k)
        c, h = hit_rate(day, k)
        got.append(g), best.append(b), ch.append(c), dh.append(h)
    return {
        "mae": mae(d["price"], d["pred"]),
        "rmse": rmse(d["price"], d["pred"]),
        "spread_captured": float(np.sum(got) / np.sum(best)),
        "hit_cheap": float(np.mean(ch)),
        "hit_dear": float(np.mean(dh)),
        "days": len(got),
    }


def block_bootstrap_ci(x: np.ndarray, block: int = 7, reps: int = 2000, seed: int = 0):
    """Mean and 95% CI of a daily series, resampling blocks of consecutive days."""
    rng = np.random.default_rng(seed)
    n = len(x)
    nb = int(np.ceil(n / block))
    starts = rng.integers(0, n - block + 1, size=(reps, nb))
    means = np.array([np.concatenate([x[s : s + block] for s in row])[:n].mean() for row in starts])
    return float(x.mean()), float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))
