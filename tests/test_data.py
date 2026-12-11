import numpy as np
import pandas as pd
import pytest

from edp.data import constant_runs, gap_runs, local_days, to_hourly_grid, zone_frame


def hourly(values, start="2020-01-01", tz="UTC"):
    return pd.Series(values, index=pd.date_range(start, periods=len(values), freq="h", tz=tz))


def test_zone_frame_renames_and_drops_missing_columns():
    raw = pd.DataFrame({"DK_1_price_day_ahead": [1.0], "DK_1_wind_generation_actual": [2.0]})
    out = zone_frame(
        raw,
        "DK_1",
        {
            "price": "price_day_ahead",
            "solar": "solar_generation_actual",
            "wind": "wind_generation_actual",
        },
    )
    assert list(out.columns) == ["price", "wind"]


def test_grid_exposes_missing_hours_and_rejects_duplicates():
    s = hourly([1.0, 2.0, 3.0, 4.0]).drop(hourly([0] * 4).index[2]).to_frame("p")
    g = to_hourly_grid(s)
    assert len(g) == 4 and g["p"].isna().sum() == 1
    dup = pd.concat([s, s.iloc[:1]])
    with pytest.raises(ValueError):
        to_hourly_grid(dup)


def test_gap_runs():
    s = hourly([1, np.nan, np.nan, 2, np.nan, 3])
    assert sorted(gap_runs(s).tolist()) == [1, 2]
    assert gap_runs(hourly([1, 2, 3])).empty


def test_constant_runs_flags_stale_fill_only():
    s = hourly([5.0] * 6 + [1.0, 2.0, 3.0] + [7.0] * 5)
    assert constant_runs(s, min_len=6) == 1


def test_local_days_have_23_hours_on_spring_dst_day():
    idx = pd.date_range("2020-03-28 23:00", periods=48, freq="h", tz="UTC")
    d = local_days(pd.DataFrame({"x": 1.0}, index=idx), "Europe/Copenhagen")
    counts = d.groupby("local_date").size()
    assert counts.iloc[0] == 23


def _toy(n_days=40, seed=0):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2019-01-01", periods=n_days * 24, freq="h", tz="UTC")
    return pd.DataFrame(
        {
            "price": 30
            + 10 * np.sin(np.arange(len(idx)) * 2 * np.pi / 24)
            + rng.normal(0, 2, len(idx)),
            "load_forecast": 5000 + rng.normal(0, 50, len(idx)),
            "wind": rng.uniform(0, 100, len(idx)),
            "solar": rng.uniform(0, 50, len(idx)),
        },
        index=idx,
    )


def test_features_never_use_the_target_day():
    from edp.features import FEATURES, build_dataset

    z = _toy()
    base = build_dataset(z, "UTC")
    day = pd.Timestamp("2019-01-30")
    z2 = z.copy()
    mask = z2.index.tz_convert("UTC").tz_localize(None).normalize() == day
    z2.loc[mask, ["price", "wind", "solar"]] = 9999.0  # corrupt day D (prices, wind, solar)
    alt = build_dataset(z2, "UTC")
    rows = base["local_date"] == day
    pd.testing.assert_frame_equal(base.loc[rows, FEATURES], alt.loc[rows, FEATURES])


def test_rolling_interval_ignores_last_two_days():
    from edp.forecast import rolling_interval

    z = _toy(60)
    df = pd.DataFrame({"price": z["price"], "med": z["price"] - 1.0})
    df["local_date"] = df.index.tz_localize(None).normalize()
    ri = rolling_interval(df, "med")
    assert ri["r10"].iloc[: 20 * 24].isna().all() and ri["r10"].iloc[-1] == pytest_approx(
        df["med"].iloc[-1] + 1.0
    )
    # corrupt only the previous day's price: the interval for the next day must not change
    df2 = df.copy()
    last_two = df2["local_date"] >= df2["local_date"].max() - pd.Timedelta(days=1)
    df2.loc[last_two, "price"] += 500
    ri2 = rolling_interval(df2, "med")
    same_day = df2["local_date"] == df2["local_date"].max()
    pd.testing.assert_series_equal(
        ri.loc[same_day, "r90"] - df.loc[same_day, "med"],
        ri2.loc[same_day, "r90"] - df2.loc[same_day, "med"],
    )


def pytest_approx(x):
    return pytest.approx(x)
