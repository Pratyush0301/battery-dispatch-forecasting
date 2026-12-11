import numpy as np
import pytest

from edp.dispatch import Battery, day_revenue, end_soc, rule_day, solve_day


def dp_best(prices, power=1, energy=4, soc0=2):
    """Exhaustive dynamic programme on an integer grid (efficiency 1, integer powers)."""
    n = len(prices)
    neg = -1e18
    v = np.full(energy + 1, neg)
    v[soc0] = 0.0
    for t in range(n):
        nv = np.full(energy + 1, neg)
        for s in range(energy + 1):
            if v[s] == neg:
                continue
            for a in range(-power, power + 1):  # a > 0 discharge
                s2 = s - a
                if 0 <= s2 <= energy:
                    nv[s2] = max(nv[s2], v[s] + prices[t] * a)
        v = nv
    return v[soc0]


@pytest.mark.parametrize("seed", range(20))
def test_lp_matches_dynamic_programme_without_losses(seed):
    rng = np.random.default_rng(seed)
    p = rng.normal(30, 15, 24)
    b = Battery(power_mw=1, energy_mwh=4, eta_round_trip=1.0, soc0_frac=0.5)
    c, d = solve_day(p, b)
    assert day_revenue(p, c, d, b) == pytest.approx(dp_best(p), abs=1e-6)


def test_flat_prices_earn_nothing_and_losses_cost_money():
    b = Battery()
    c, d = solve_day(np.full(24, 40.0), b)
    assert day_revenue(np.full(24, 40.0), c, d, b) == pytest.approx(0.0, abs=1e-6)


def test_limits_and_terminal_state_hold():
    rng = np.random.default_rng(1)
    b = Battery(eta_round_trip=0.85)
    p = rng.normal(30, 20, 24)
    c, d = solve_day(p, b)
    assert c.max() <= b.power_mw + 1e-9 and d.max() <= b.power_mw + 1e-9
    soc = b.soc0 + np.cumsum(b.eta * c - d / b.eta)
    assert soc.min() >= -1e-7 and soc.max() <= b.energy_mwh + 1e-7
    assert end_soc(c, d, b) == pytest.approx(b.soc0, abs=1e-7)


def test_lower_efficiency_never_earns_more():
    rng = np.random.default_rng(2)
    p = rng.normal(30, 20, 24)
    rev = []
    for eta in (1.0, 0.9, 0.8):
        b = Battery(eta_round_trip=eta)
        c, d = solve_day(p, b)
        rev.append(day_revenue(p, c, d, b))
    assert rev[0] >= rev[1] >= rev[2]


def test_cycle_cost_reduces_throughput():
    rng = np.random.default_rng(3)
    p = rng.normal(30, 20, 24)
    _, d0 = solve_day(p, Battery(cycle_cost=0.0))
    _, d1 = solve_day(p, Battery(cycle_cost=30.0))
    assert d1.sum() <= d0.sum() + 1e-9


def test_rule_respects_energy_limits_and_perfect_foresight_beats_it():
    rng = np.random.default_rng(4)
    b = Battery()
    for _ in range(30):
        p = rng.normal(30, 20, 24)
        c, d = rule_day(rng.normal(30, 20, 24), b, k=2)
        soc = b.soc0 + np.cumsum(b.eta * c - d / b.eta)
        assert soc.min() >= -1e-9 and soc.max() <= b.energy_mwh + 1e-9
        cp, dp = solve_day(p, b)
        assert day_revenue(p, cp, dp, b) >= day_revenue(p, c, d, b) - 1e-9


def test_sell_prices_below_buy_prices_stop_trading():
    b = Battery()
    p = np.array([10.0] * 12 + [50.0] * 12)
    c, d = solve_day(p, b)
    assert d.sum() > 0
    c2, d2 = solve_day(p, b, sell=p - 200.0)  # selling is believed to be worthless
    assert d2.sum() == pytest.approx(0.0, abs=1e-9)
    assert c2.sum() == pytest.approx(0.0, abs=1e-9)


def test_scale_amplitude_keeps_daily_mean():
    import pandas as pd

    from edp.planning import scale_amplitude

    df = pd.DataFrame({"local_date": [1] * 4 + [2] * 4, "f": [1.0, 2, 3, 4, 10, 10, 10, 10]})
    s = scale_amplitude(df, "f", 3.0)
    assert s.groupby(df["local_date"]).mean().tolist() == pytest.approx([2.5, 10.0])
    assert s.iloc[3] - s.iloc[0] == pytest.approx(9.0)
