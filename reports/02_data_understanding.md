# Data understanding

## DK_1 (main)

- Price span 2015-01-01 to 2020-09-30: 50,399 hours, **13 missing** (7 gaps, longest 2 h).
- Runs of 6+ identical consecutive prices: 0.
- `load_actual`: 1 missing hours
- `load_forecast`: 1 missing hours
- `wind`: 1 missing hours
- `solar`: 10 missing hours

Price by year (EUR/MWh for DK_1, GBP/MWh for GB_GBN):

| year | mean | std | min | p99 | max | neg_hours |
|---|---|---|---|---|---|---|
| 2015 | 22.9 | 11.1 | -31.4 | 55.5 | 99.8 | 65.0 |
| 2016 | 26.7 | 9.8 | -53.6 | 57.7 | 105.0 | 62.0 |
| 2017 | 30.1 | 10.7 | -50.0 | 62.7 | 120.0 | 84.0 |
| 2018 | 44.1 | 15.1 | -15.0 | 81.7 | 144.3 | 51.0 |
| 2019 | 38.5 | 13.2 | -48.3 | 69.8 | 109.5 | 132.0 |
| 2020 | 24.0 | 15.8 | -58.8 | 65.8 | 200.0 | 145.0 |

Local days with 23-25 priced hours: 2093; days with fewer: 8.

Daily price spread (max minus min), the raw material of battery revenue:

| year | mean daily max-min | median |
|---|---|---|
| 2015 | 19.6 | 17.0 |
| 2016 | 15.5 | 13.6 |
| 2017 | 21.2 | 19.0 |
| 2018 | 26.9 | 23.9 |
| 2019 | 26.3 | 22.9 |
| 2020 | 28.7 | 26.0 |

- Price autocorrelation at lag 1 h / 24 h / 168 h: 0.95 / 0.70 / 0.60
- TSO day-ahead load forecast: MAPE 1.1% against actual load.
- Correlation of price with same-hour wind generation: -0.34

Chronological split (UTC):

- train: 2015-01-01 to 2017-12-31, 26,297 priced hours
- tune: 2018-01-01 to 2019-12-31, 17,516 priced hours
- test: 2020-01-01 to 2020-09-30, 6,573 priced hours

## GB_GBN (robustness)

- Price span 2015-01-02 to 2020-09-30: 50,376 hours, **86 missing** (11 gaps, longest 24 h).
- Runs of 6+ identical consecutive prices: 2.
- `load_actual`: 6 missing hours
- `load_forecast`: 120 missing hours
- `wind`: 39 missing hours
- `solar`: 45 missing hours

Price by year (EUR/MWh for DK_1, GBP/MWh for GB_GBN):

| year | mean | std | min | p99 | max | neg_hours |
|---|---|---|---|---|---|---|
| 2015 | 40.2 | 10.7 | 0.0 | 78.8 | 167.9 | 0.0 |
| 2016 | 40.5 | 31.7 | 7.0 | 118.1 | 999.0 | 0.0 |
| 2017 | 45.3 | 12.6 | 1.6 | 85.0 | 149.9 | 0.0 |
| 2018 | 57.4 | 13.1 | 9.1 | 95.0 | 191.6 | 0.0 |
| 2019 | 42.9 | 11.7 | -2.8 | 78.0 | 134.6 | 1.0 |
| 2020 | 31.2 | 12.5 | -38.8 | 63.8 | 187.1 | 80.0 |

Local days with 23-25 priced hours: 2090; days with fewer: 9.

Daily price spread (max minus min), the raw material of battery revenue:

| year | mean daily max-min | median |
|---|---|---|
| 2015 | 40.6 | 40.0 |
| 2016 | 69.3 | 42.6 |
| 2017 | 41.5 | 38.9 |
| 2018 | 40.6 | 37.0 |
| 2019 | 31.8 | 29.6 |
| 2020 | 30.0 | 25.8 |

- Price autocorrelation at lag 1 h / 24 h / 168 h: 0.74 / 0.68 / 0.62
- TSO day-ahead load forecast: MAPE 7.2% against actual load.
- Correlation of price with same-hour wind generation: -0.09

Chronological split (UTC):

- train: 2015-01-01 to 2017-12-31, 26,225 priced hours
- tune: 2018-01-01 to 2019-12-31, 17,492 priced hours
- test: 2020-01-01 to 2020-09-30, 6,573 priced hours

