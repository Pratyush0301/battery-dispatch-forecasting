"""Features for forecasting the 24 prices of local day D using only what is known on day D-1.

Information set (auction gate closure is around noon on D-1, so this is conservative):
- all prices of days up to D-1 (lags of 24 h or more relative to the target hour);
- the grid operator's day-ahead load forecast for day D;
- wind and solar generation with a lag of 48 h (actuals of day D-1 are not all known yet).
Wind and solar actuals of the target hour itself are never used.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

FEATURES = [
    "hour", "dow", "month",
    "price_l24", "price_l48", "price_l168",
    "prev_mean", "prev_min", "prev_max", "prev_spread", "mean7",
    "load_fc", "load_fc_day_mean", "load_fc_vs_week",
    "wind_l48", "solar_l48",
]  # fmt: skip


def _by_prev_day(daily: pd.Series, dates: pd.Series) -> np.ndarray:
    """Value of a per-day series for the day before each row's local date."""
    shifted = daily.copy()
    shifted.index = shifted.index + pd.Timedelta(days=1)
    return shifted.reindex(pd.DatetimeIndex(dates)).to_numpy()


def build_dataset(z: pd.DataFrame, tz: str) -> pd.DataFrame:
    """One row per UTC hour with the target (price) and day-ahead features."""
    loc = z.index.tz_convert(tz)
    df = pd.DataFrame(index=z.index)
    df["price"] = z["price"]
    df["local_date"] = loc.tz_localize(None).normalize()
    df["hour"], df["dow"], df["month"] = loc.hour, loc.day_of_week, loc.month
    for lag in (24, 48, 168):
        df[f"price_l{lag}"] = z["price"].shift(lag)

    days = pd.date_range(df["local_date"].min(), df["local_date"].max(), freq="D")
    g = z["price"].groupby(df["local_date"])
    daily = pd.DataFrame({"mean": g.mean(), "min": g.min(), "max": g.max()}).reindex(days)
    mean7 = daily["mean"].rolling(7, min_periods=5).mean()
    df["prev_mean"] = _by_prev_day(daily["mean"], df["local_date"])
    df["prev_min"] = _by_prev_day(daily["min"], df["local_date"])
    df["prev_max"] = _by_prev_day(daily["max"], df["local_date"])
    df["prev_spread"] = df["prev_max"] - df["prev_min"]
    df["mean7"] = _by_prev_day(mean7, df["local_date"])

    lf = z.get("load_forecast", pd.Series(np.nan, index=z.index))
    df["load_fc"] = lf
    lf_day = lf.groupby(df["local_date"]).mean().reindex(days)
    df["load_fc_day_mean"] = lf_day.reindex(pd.DatetimeIndex(df["local_date"])).to_numpy()
    week = lf_day.rolling(7, min_periods=5).mean()
    df["load_fc_vs_week"] = df["load_fc_day_mean"] / _by_prev_day(week, df["local_date"])
    df["wind_l48"] = z["wind"].shift(48) if "wind" in z else np.nan
    df["solar_l48"] = z["solar"].shift(48) if "solar" in z else np.nan

    n = df["price"].groupby(df["local_date"]).transform("count")
    df["full_day"] = n == 24
    return df
