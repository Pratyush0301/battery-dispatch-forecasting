"""Naive benchmarks and LightGBM quantile models for the day-ahead price."""

from __future__ import annotations

import lightgbm as lgb
import numpy as np
import pandas as pd

from edp.features import FEATURES

NAIVE = {
    "naive_yesterday": lambda d: d["price_l24"],
    "naive_last_week": lambda d: d["price_l168"],
    "naive_mean_24_168": lambda d: (d["price_l24"] + d["price_l168"]) / 2,
}


def fit_quantile(train: pd.DataFrame, alpha: float, params: dict, seed: int) -> lgb.LGBMRegressor:
    """One LightGBM model for one quantile. With detrend=True it learns price minus the 7-day
    level, because trees cannot extrapolate to price levels they have not seen."""
    train = train[train["price"].notna()]
    y = train["price"] - (train["mean7"] if params["detrend"] else 0.0)
    ok = y.notna()
    model = lgb.LGBMRegressor(
        objective="quantile",
        alpha=alpha,
        n_estimators=params["n_estimators"],
        num_leaves=params["num_leaves"],
        learning_rate=0.05,
        min_child_samples=50,
        subsample=0.8,
        subsample_freq=1,
        colsample_bytree=0.8,
        random_state=seed,
        n_jobs=4,
        verbose=-1,
    )
    return model.fit(train.loc[ok, FEATURES], y[ok])


def predict_quantile(model: lgb.LGBMRegressor, data: pd.DataFrame, detrend: bool) -> pd.Series:
    pred = model.predict(data[FEATURES])
    return pd.Series(pred + (data["mean7"].to_numpy() if detrend else 0.0), index=data.index)


def fit_predict(train, test, params, quantiles, seed) -> pd.DataFrame:
    out = {}
    for q in quantiles:
        m = fit_quantile(train, q, params, seed)
        out[f"q{int(q * 100):02d}"] = predict_quantile(m, test, params["detrend"])
    q = pd.DataFrame(out)
    return q.apply(np.sort, axis=1, result_type="broadcast")  # no crossing quantiles


def rolling_interval(
    df: pd.DataFrame, med_col: str, window_days: int = 90, quantiles=(0.1, 0.9), min_days: int = 20
) -> pd.DataFrame:
    """Median forecast plus empirical quantiles of its own past errors.

    For local day D only the errors of days D-window-1 .. D-2 are used (day D-1 is not fully
    known when the forecast is made), so the interval adapts to the current price regime without
    looking ahead. Days with fewer than min_days of history get NaN.
    """
    err = (
        (df["price"] - df[med_col]).groupby(df["local_date"]).apply(lambda s: s.dropna().to_numpy())
    )
    dates = list(err.index)
    out = {q: {} for q in quantiles}
    for d in dates:
        past = [
            err.iloc[j]
            for j in range(len(dates))
            if pd.Timedelta(days=2) <= d - dates[j] <= pd.Timedelta(days=window_days + 1)
        ]
        if len(past) < min_days:
            continue
        pooled = np.concatenate(past)
        for q in quantiles:
            out[q][d] = np.quantile(pooled, q)
    res = pd.DataFrame(index=df.index)
    for q in quantiles:
        off = pd.Series(out[q]).reindex(pd.DatetimeIndex(df["local_date"])).to_numpy()
        res[f"r{int(q * 100):02d}"] = df[med_col].to_numpy() + off
    return res
