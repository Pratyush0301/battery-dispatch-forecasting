# Project B plan: forecasts that feed a battery dispatch

## Business question

A battery owner must commit a charge/discharge schedule for tomorrow before tomorrow's prices
are known to them in advance of the auction. How much money does a better forecast make, and
when is a simple rule good enough?

## Data (to confirm after download)

Open Power System Data, "Time series" package, version 2020-10-06, hourly file
`time_series_60min_singleindex.csv` (130 MB, 300 columns), sourced from ENTSO-E Transparency.
Candidate columns for Germany/Luxembourg: `DE_LU_price_day_ahead`, `DE_load_actual_*`,
`DE_load_forecast_*`, `DE_wind_generation_actual`, `DE_solar_generation_actual`.

**Licence: not yet confirmed.** What I verified: the repository code is MIT and the site text is
CC BY. The data licence is not stated in `datapackage.json` or the repository README. The data
comes from ENTSO-E, whose reuse terms must be read before anything derived is published.
No data will be committed until this is settled.

Open data checks: price coverage per bidding zone (DE_LU exists only from 2018-10-01, so about
two years), missing hours, daylight-saving duplicates, negative prices.

## Method

1. Forecast next-day hourly price, with quantiles (LightGBM, benchmarks: same hour yesterday and
   last week, and the exchange's own load forecast as a feature).
2. Dispatch by linear programme (scipy `linprog` / HiGHS): maximise revenue over 24 hours given
   power, energy and round-trip-efficiency limits, state of charge carried between days.
3. Compare on realised prices: perfect foresight (upper bound), forecast-driven LP, a simple
   rule (charge in the cheapest k hours, discharge in the dearest k), do nothing.
4. Value of a forecast: revenue gap closed versus the rule; revenue vs forecast error;
   robustness (quantile-based or risk-aware schedule), battery size and efficiency sensitivity.
5. Chronological split; settings fixed on the earlier period, the last months scored once.

## Out of scope

Intraday and balancing markets, degradation costs (stated as a limitation, optionally a
throughput penalty), market impact of the battery.

## Risks

Short price history; 2020 is unusual (COVID, negative prices); synthetic battery parameters are
assumptions, not a real asset.
