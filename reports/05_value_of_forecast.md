# What a forecast is worth (tune period 2018-2019; test untouched)

## DK_1 (main): 701 days, EUR per MW per day

Reference: perfect foresight 38.9, LP on best naive 24.2, LP on LightGBM median 18.3.

### A. Restoring the forecast amplitude

Planning price = day mean + a x (forecast - day mean). Mean daily revenue:

| a | 2018 | 2019 | both years |
|---|---|---|---|
| 1.0 | 18.0 | 18.7 | 18.3 |
| 1.5 | 20.1 | 21.0 | 20.6 |
| 2.0 | 20.7 | 21.8 | 21.2 |
| 2.5 | 20.9 | 21.8 | 21.4 |
| 3.0 | 20.7 | 21.5 | 21.1 |

Out-of-year check: a chosen on 2018 = 2.5, scored on 2019: 21.8 (unscaled 18.7); a chosen on 2019 = 2.5, scored on 2018: 20.9 (unscaled 18.0).

Best over both years: a = 2.5. Gain over unscaled median: +3.0 (95% CI +2.1 to +4.1) per day; over LP on best naive: -2.8 (95% CI -4.1 to -1.7).

### B. Revenue against forecast noise

Plan on true price + Gaussian noise (iid per hour), mean of 3 seeds. MAE here is the mean absolute noise.

| noise sd | plan MAE | revenue/day | share of perfect |
|---|---|---|---|
| 0 | 0.0 | 38.9 | 100.0% |
| 2 | 1.6 | 33.9 | 87.1% |
| 5 | 4.0 | 15.7 | 40.3% |
| 10 | 8.0 | -5.7 | -14.6% |
| 20 | 15.9 | -25.6 | -66.0% |

For comparison, real forecasts: LightGBM median MAE 7.7 -> 18.3; best naive MAE 7.6 -> 24.2; scaled LightGBM MAE 8.7 -> 21.4.

### C. Risk-aware plans (buy at a high, sell at a low estimate)

Plans on the scaled median. Risk columns describe daily revenue on realised prices.

| lambda | mean/day | 5th percentile day | days with a loss | sd of daily revenue |
|---|---|---|---|---|
| 0.0 | 21.4 | -5.0 | 12.3% | 21.8 |
| 0.25 | 19.1 | -1.5 | 7.8% | 19.6 |
| 0.5 | 16.3 | -1.2 | 6.3% | 18.7 |
| 1.0 | 9.6 | 0.0 | 3.3% | 14.9 |

### D. Battery sensitivities (plan on the scaled LightGBM forecast)

| setting | revenue/day | perfect | share |
|---|---|---|---|
| 1 h duration | 11.4 | 21.8 | 52.1% |
| 2 h duration | 21.4 | 38.9 | 55.0% |
| 4 h duration | 34.1 | 59.5 | 57.2% |
| efficiency 0.8 | 11.1 | 28.5 | 38.8% |
| efficiency 0.88 | 21.4 | 38.9 | 55.0% |
| efficiency 0.95 | 33.0 | 50.2 | 65.8% |
| cycle cost 0 | 21.4 | 38.9 | 55.0% |
| cycle cost 5 | 9.6 | 26.5 | 36.4% |
| cycle cost 10 | 2.7 | 17.9 | 14.8% |

Rank correlation between a day's forecast MAE and its regret (perfect minus scaled plan): 0.43.

## GB_GBN (robustness): 696 days, GBP per MW per day

Reference: perfect foresight 62.3, LP on best naive 46.5, LP on LightGBM median 47.6.

### A. Restoring the forecast amplitude

Planning price = day mean + a x (forecast - day mean). Mean daily revenue:

| a | 2018 | 2019 | both years |
|---|---|---|---|
| 1.0 | 52.3 | 43.0 | 47.6 |
| 1.5 | 51.8 | 42.9 | 47.2 |
| 2.0 | 50.9 | 42.2 | 46.4 |
| 2.5 | 49.9 | 41.7 | 45.7 |
| 3.0 | 49.0 | 41.2 | 45.0 |

Out-of-year check: a chosen on 2018 = 1.0, scored on 2019: 43.0 (unscaled 43.0); a chosen on 2019 = 1.0, scored on 2018: 52.3 (unscaled 52.3).

Best over both years: a = 1.0. Gain over unscaled median: +0.0 (95% CI +0.0 to +0.0) per day; over LP on best naive: +1.0 (95% CI +0.4 to +1.6).

### B. Revenue against forecast noise

Plan on true price + Gaussian noise (iid per hour), mean of 3 seeds. MAE here is the mean absolute noise.

| noise sd | plan MAE | revenue/day | share of perfect |
|---|---|---|---|
| 0 | 0.0 | 62.3 | 100.0% |
| 2 | 1.6 | 58.6 | 94.1% |
| 5 | 4.0 | 42.8 | 68.7% |
| 10 | 8.0 | 15.2 | 24.4% |
| 20 | 15.9 | -16.1 | -25.9% |

For comparison, real forecasts: LightGBM median MAE 4.9 -> 47.6; best naive MAE 5.2 -> 46.5; scaled LightGBM MAE 4.9 -> 47.6.

### C. Risk-aware plans (buy at a high, sell at a low estimate)

Plans on the scaled median. Risk columns describe daily revenue on realised prices.

| lambda | mean/day | 5th percentile day | days with a loss | sd of daily revenue |
|---|---|---|---|---|
| 0.0 | 47.6 | 16.4 | 0.4% | 22.8 |
| 0.25 | 45.6 | 14.8 | 0.6% | 23.0 |
| 0.5 | 41.0 | 11.6 | 0.6% | 22.7 |
| 1.0 | 30.1 | 0.0 | 0.3% | 23.4 |

### D. Battery sensitivities (plan on the scaled LightGBM forecast)

| setting | revenue/day | perfect | share |
|---|---|---|---|
| 1 h duration | 27.0 | 36.3 | 74.4% |
| 2 h duration | 47.6 | 62.3 | 76.3% |
| 4 h duration | 68.4 | 88.6 | 77.2% |
| efficiency 0.8 | 30.1 | 43.8 | 68.7% |
| efficiency 0.88 | 47.6 | 62.3 | 76.3% |
| efficiency 0.95 | 64.9 | 80.7 | 80.4% |
| cycle cost 0 | 47.6 | 62.3 | 76.3% |
| cycle cost 5 | 30.9 | 44.8 | 69.0% |
| cycle cost 10 | 19.4 | 30.8 | 63.0% |

Rank correlation between a day's forecast MAE and its regret (perfect minus scaled plan): 0.53.

