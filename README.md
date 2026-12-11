# What is a price forecast worth to a battery?

A battery earns money by charging when electricity is cheap and discharging when it is dear.
Tomorrow's 24 hourly prices decide how much. This project forecasts the day-ahead price, feeds
the forecast to a **linear programme** that schedules a battery, and measures **how much money
each kind of forecast actually makes** on realised prices, against perfect foresight and a
simple rule.

## Results (final run on January–September 2020, settings frozen beforehand, run once)

Revenue per MW of power per day, on realised prices. Battery: 1 MW / 2 MWh, 88% round-trip
efficiency, starts and ends each day at 50% charge, no degradation cost (assumptions, not a
real asset). DK_1 is West Denmark (EUR), GB is Great Britain (GBP).

| Policy | DK_1 | GB |
|---|---|---|
| Perfect foresight (upper bound) | 51.9 | 53.2 |
| LP on a naive forecast (average of yesterday and last week) | 37.4 (72%) | 40.8 (77%) |
| LP on the LightGBM forecast | 30.4 (59%) | 38.7 (73%) |
| Simple rule (charge in yesterday's 2 cheapest hours, discharge in its 2 dearest) | 20.3 (39%) | 28.5 (54%) |

- **The optimiser matters more than the forecast model.** An LP on a trivial forecast earns
  17.1 more per day than the rule in DK_1 and 12.4 more in GB.
- **A lower forecast error did not mean more money.** LightGBM had a lower MAE than the naive
  average in both markets (8.51 vs 8.79 in DK_1, 5.14 vs 5.40 in GB) but earned less: −7.0 per
  day in DK_1 (95% CI −10.0 to −3.9) and −2.2 in GB (−3.9 to −0.7). A battery needs the *shape*
  and *size* of the day's peaks. A forecast tuned for absolute error is shrunk towards the day's
  average, so the plan trades too little.
- **That was not what the tune period suggested for GB.** There LightGBM was slightly ahead
  (+1.1 per day), and it did not hold in 2020. This is reported as it came out.
- **Cycle cost decides viability.** At 10 per MWh discharged, DK_1 revenue falls from 30.4 to
  4.1 per day. Efficiency is the next biggest lever (0.80 → 20.0, 0.95 → 40.3).
- 2020 is a harder regime than the training years (lower prices, COVID, very large spreads in
  September), so shares of perfect foresight are lower than in the tune period for GB and about
  unchanged for DK_1.

Details: [reports/06_final_results.md](reports/06_final_results.md). Everything before the final
run used only 2015–2019: [forecasts](reports/03_forecast_tune.md),
[dispatch](reports/04_dispatch_tune.md), [value of a forecast](reports/05_value_of_forecast.md).
The expectations I wrote down before the run are in
[reports/06_frozen_settings.json](reports/06_frozen_settings.json).

## Data

Open Power System Data, Time series package, version 2020-10-06, hourly file
(`time_series_60min_singleindex.csv`), which republishes ENTSO-E Transparency Platform data.
Citation: Open Power System Data. 2020. Data Package Time series. Version 2020-10-06.
https://doi.org/10.25832/time_series/2020-10-06. Primary data: ENTSO-E Transparency Platform.

**The data licence was not confirmed.** The OPSD repository code is MIT and its site text is
CC BY, but no data licence is stated in the package metadata. Because of that, **no data and no
derived data files are committed**: the repository holds code, tests and aggregate reports only.
Download the file yourself and put it in `data/raw/` (its SHA-256 is in `config/config.yaml`).

Main market DK_1 and robustness market GB_GBN were chosen after checking price coverage: the
German–Luxembourg series only starts in October 2018. See [reports/02_data_understanding.md](reports/02_data_understanding.md).

## Method

1. **Forecast** the 24 prices of the next local day using only what is known the day before:
   price lags of 24 h or more, previous-day statistics, the grid operator's day-ahead load
   forecast, and wind and solar lagged by 48 h. The dataset has *no* day-ahead wind or solar
   forecast, only actuals, so same-hour wind would leak the future and is never used. A test
   corrupts the target day and checks that no feature changes.
2. **Models:** three naive benchmarks and LightGBM quantile models. The plain price level
   shifts between years, so LightGBM learns price minus its 7-day level in DK_1.
3. **Dispatch:** each day is a linear programme (HiGHS via scipy): maximise revenue given power,
   energy and efficiency limits, ending the day at the starting charge. It is checked against an
   exhaustive dynamic programme on random days. Revenue is always scored on realised prices.
4. **Comparison:** perfect foresight, LP on each forecast, a simple rule, and doing nothing.
5. **Discipline:** train 2015–2017, tune 2018–2019, test January–September 2020 scored once
   (guarded by a frozen-settings file and a lock file). Confidence intervals resample blocks of
   7 consecutive days.

## Reproduce

```bash
pip install -e ".[dev,docs]"
python scripts/verify_data.py        # checksum and shape
python scripts/explore_data.py       # reports/02
python scripts/train_forecast.py     # reports/03 (tune period)
python scripts/run_dispatch.py       # reports/04
python scripts/run_value.py          # reports/05 (about 3 minutes)
python scripts/run_final.py --dry-run
python scripts/run_final.py          # reports/06, refuses to run twice
pytest -q && ruff check .
```

## Limitations

- **Price taker, one asset, day-ahead only.** No intraday or balancing markets, no market
  impact, no degradation model (cycle cost is only a sensitivity), and no carry-over of energy
  between days.
- **Battery parameters are assumptions**, not a real asset.
- **Few test months and one regime.** Nine months of 2020, two markets, and 2020 was unusual.
- **No day-ahead wind or solar forecast** is available in this dataset, which caps what any
  forecast here can know.
- **The amplitude correction** (DK_1 only) was chosen on 2018–2019 and only partly helped.
- **Licence unresolved** for the data (see above).
