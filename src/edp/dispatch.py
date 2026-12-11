"""Battery dispatch: a day-ahead linear programme and a simple rule.

Each local day is optimised on its own. The battery starts the day at soc0 and must end at soc0,
so days are independent (carrying energy over would need a value for end-of-day energy, which
would itself have to be forecast; this is listed as a limitation). The battery is a price taker.
Revenue is always computed on realised prices, whatever prices the schedule was planned on.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.optimize import linprog


@dataclass(frozen=True)
class Battery:
    power_mw: float = 1.0
    energy_mwh: float = 2.0
    eta_round_trip: float = 0.88
    soc0_frac: float = 0.5
    cycle_cost: float = 0.0

    @property
    def eta(self) -> float:  # one-way efficiency
        return float(np.sqrt(self.eta_round_trip))

    @property
    def soc0(self) -> float:
        return self.soc0_frac * self.energy_mwh


def solve_day(
    prices: np.ndarray, b: Battery, sell: np.ndarray | None = None
) -> tuple[np.ndarray, np.ndarray]:
    """Optimal (charge, discharge) in MW for each hour, maximising
    sum(sell*d - prices*c) - cost*sum(d). `sell` defaults to `prices`; a risk-averse plan buys at
    a high and sells at a low price estimate."""
    n = len(prices)
    sell = prices if sell is None else sell
    # variables: c[0..n-1], d[0..n-1], s[1..n]  (s[t] = energy at the end of hour t-1)
    cost = np.concatenate([prices, -sell + b.cycle_cost, np.zeros(n)])
    A = np.zeros((n, 3 * n))
    rhs = np.zeros(n)
    for t in range(n):
        A[t, 2 * n + t] = 1.0  # s[t+1]
        if t > 0:
            A[t, 2 * n + t - 1] = -1.0  # - s[t]
        A[t, t] = -b.eta  # - eta*c[t]
        A[t, n + t] = 1.0 / b.eta  # + d[t]/eta
    rhs[0] = b.soc0  # s[0] is the fixed start of day
    bounds = [(0, b.power_mw)] * (2 * n) + [(0, b.energy_mwh)] * n
    bounds[-1] = (b.soc0, b.soc0)  # end the day where it started
    res = linprog(cost, A_eq=A, b_eq=rhs, bounds=bounds, method="highs")
    if not res.success:
        raise RuntimeError(f"dispatch LP failed: {res.message}")
    return np.maximum(res.x[:n], 0.0), np.maximum(res.x[n : 2 * n], 0.0)


def rule_day(signal: np.ndarray, b: Battery, k: int) -> tuple[np.ndarray, np.ndarray]:
    """Charge in the k cheapest hours of the signal, discharge in the k dearest, subject to
    the energy limits. No optimiser: hours are visited in time order and the battery acts if it
    can. It may end the day away from soc0 (valued in day_revenue)."""
    n = len(signal)
    order = np.argsort(signal)
    cheap, dear = set(order[:k]), set(order[-k:])
    c, d = np.zeros(n), np.zeros(n)
    soc = b.soc0
    for t in range(n):
        if t in dear:
            out = min(b.power_mw, soc * b.eta)
            d[t] = out
            soc -= out / b.eta
        elif t in cheap:
            inn = min(b.power_mw, (b.energy_mwh - soc) / b.eta)
            c[t] = inn
            soc += inn * b.eta
    return c, d


def end_soc(c: np.ndarray, d: np.ndarray, b: Battery) -> float:
    return b.soc0 + float(b.eta * c.sum() - d.sum() / b.eta)


def day_revenue(prices: np.ndarray, c: np.ndarray, d: np.ndarray, b: Battery) -> float:
    """Realised revenue. Energy left over (or missing) at the end of the day relative to the
    start is valued at the day's mean realised price, so policies that do not return to soc0
    are neither rewarded nor punished for it."""
    cash = float(np.dot(prices, d - c)) - b.cycle_cost * float(d.sum())
    return cash + (end_soc(c, d, b) - b.soc0) * float(prices.mean()) * b.eta


def revenue_series(ev, planner, b: Battery):
    """Daily realised revenue of a planner. ev holds complete local days with a `price` column;
    planner(day) returns (buy_prices, sell_prices) arrays to plan on."""
    import pandas as pd

    out = {}
    for date, day in ev.groupby("local_date"):
        buy, sell = planner(day)
        c, d = solve_day(np.asarray(buy, float), b, np.asarray(sell, float))
        out[date] = day_revenue(day["price"].to_numpy(), c, d, b)
    return pd.Series(out)
