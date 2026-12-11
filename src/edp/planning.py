"""Turn forecasts into the prices a schedule is planned on."""

from __future__ import annotations

import pandas as pd


def scale_amplitude(df: pd.DataFrame, col: str, a: float) -> pd.Series:
    """Keep each day's mean forecast, multiply the deviations from it by a. Forecasts that minimise
    absolute error are shrunk towards the average; a > 1 restores the size of the peaks."""
    m = df.groupby("local_date")[col].transform("mean")
    return m + a * (df[col] - m)


def risk_adjusted(df: pd.DataFrame, med: pd.Series, lam: float) -> tuple[pd.Series, pd.Series]:
    """(buy, sell) prices: buy at median + lam*(q90 - median), sell at median - lam*(median - q10).
    lam = 0 is the plain median plan, lam = 1 is the most cautious."""
    base = df["lgbm_q50"]
    return med + lam * (df["r90"] - base), med - lam * (base - df["r10"])
