# Final evaluation: DRY RUN on 2019-07..09 (inside the tune data, not a result)

## DK_1 (main): 91 complete days, EUR per MW per day

| forecast | MAE | RMSE | spread captured | cheap-hour hit | dear-hour hit |
|---|---|---|---|---|---|
| naive_yesterday | 6.12 | 9.42 | 0.709 | 0.60 | 0.53 |
| naive_last_week | 7.42 | 10.91 | 0.741 | 0.64 | 0.61 |
| naive_mean_24_168 | 5.59 | 8.28 | 0.775 | 0.66 | 0.62 |
| lgbm_q50 | 4.95 | 7.53 | 0.772 | 0.67 | 0.61 |
| lgbm_scaled | 7.12 | 9.52 | 0.772 | 0.67 | 0.61 |

Rolling 80% interval coverage after warm-up: 71.3%.

| policy | mean/day | per year | share of perfect foresight |
|---|---|---|---|
| perfect_foresight | 38.4 | 14,005 | 100.0% |
| lp_lgbm_scaled | 27.4 | 10,009 | 71.5% |
| lp_lgbm_plain | 26.2 | 9,565 | 68.3% |
| lp_naive_mean_24_168 | 27.9 | 10,171 | 72.6% |
| lp_naive_yesterday | 22.3 | 8,152 | 58.2% |
| rule_yesterday | 18.4 | 6,698 | 47.8% |
| do_nothing | 0.0 | 0 | 0.0% |

- LP on scaled LightGBM minus simple rule: +9.1 per day (+3,311 per year), 95% CI +5.3 to +15.1
- LP on scaled LightGBM minus LP on naive average: -0.4 per day (-162 per year), 95% CI -2.1 to +1.8
- LP on naive average minus simple rule: +9.5 per day (+3,473 per year), 95% CI +5.4 to +15.7
- perfect foresight minus LP on scaled LightGBM: +10.9 per day (+3,996 per year), 95% CI +8.1 to +14.2

Mean daily revenue by month:

| month | perfect_foresight | lp_lgbm_scaled | lp_naive_mean_24_168 | rule_yesterday |
|---|---|---|---|---|
| 2019-07 | 24.1 | 15.2 | 15.7 | 11.4 |
| 2019-08 | 44.2 | 31.3 | 30.7 | 23.6 |
| 2019-09 | 46.6 | 35.7 | 37.1 | 19.9 |

LP on scaled LightGBM loses money on 17.6% of days.

Sensitivity of the scaled-LightGBM plan (frozen forecast, other battery settings):

| setting | revenue/day | perfect | share |
|---|---|---|---|
| 1 h duration | 14.7 | 21.3 | 68.8% |
| 2 h duration | 27.4 | 38.4 | 71.5% |
| 4 h duration | 40.5 | 56.8 | 71.3% |
| efficiency 0.8 | 13.7 | 27.0 | 50.8% |
| efficiency 0.88 | 27.4 | 38.4 | 71.5% |
| efficiency 0.95 | 40.8 | 49.9 | 81.8% |
| cycle cost 0 | 27.4 | 38.4 | 71.5% |
| cycle cost 5 | 12.0 | 24.7 | 48.5% |
| cycle cost 10 | 0.6 | 15.2 | 4.3% |

## GB_GBN (robustness): 91 complete days, GBP per MW per day

| forecast | MAE | RMSE | spread captured | cheap-hour hit | dear-hour hit |
|---|---|---|---|---|---|
| naive_yesterday | 4.80 | 6.48 | 0.765 | 0.70 | 0.54 |
| naive_last_week | 5.64 | 7.33 | 0.816 | 0.73 | 0.56 |
| naive_mean_24_168 | 4.40 | 5.67 | 0.849 | 0.77 | 0.60 |
| lgbm_q50 | 3.97 | 5.18 | 0.879 | 0.79 | 0.63 |
| lgbm_scaled | 3.97 | 5.18 | 0.879 | 0.79 | 0.63 |

Rolling 80% interval coverage after warm-up: 74.1%.

| policy | mean/day | per year | share of perfect foresight |
|---|---|---|---|
| perfect_foresight | 47.9 | 17,476 | 100.0% |
| lp_lgbm_scaled | 39.6 | 14,460 | 82.7% |
| lp_lgbm_plain | 39.6 | 14,460 | 82.7% |
| lp_naive_mean_24_168 | 38.1 | 13,911 | 79.6% |
| lp_naive_yesterday | 32.3 | 11,777 | 67.4% |
| rule_yesterday | 23.4 | 8,549 | 48.9% |
| do_nothing | 0.0 | 0 | 0.0% |

- LP on scaled LightGBM minus simple rule: +16.2 per day (+5,911 per year), 95% CI +12.1 to +20.5
- LP on scaled LightGBM minus LP on naive average: +1.5 per day (+549 per year), 95% CI +0.3 to +2.8
- LP on naive average minus simple rule: +14.7 per day (+5,361 per year), 95% CI +10.8 to +18.7
- perfect foresight minus LP on scaled LightGBM: +8.3 per day (+3,016 per year), 95% CI +7.0 to +9.8

Mean daily revenue by month:

| month | perfect_foresight | lp_lgbm_scaled | lp_naive_mean_24_168 | rule_yesterday |
|---|---|---|---|---|
| 2019-07 | 40.0 | 33.1 | 30.7 | 18.5 |
| 2019-08 | 46.9 | 37.0 | 37.1 | 25.6 |
| 2019-09 | 56.8 | 48.8 | 46.5 | 26.2 |

LP on scaled LightGBM loses money on 0.0% of days.

Sensitivity of the scaled-LightGBM plan (frozen forecast, other battery settings):

| setting | revenue/day | perfect | share |
|---|---|---|---|
| 1 h duration | 21.2 | 27.0 | 78.7% |
| 2 h duration | 39.6 | 47.9 | 82.7% |
| 4 h duration | 57.3 | 71.4 | 80.3% |
| efficiency 0.8 | 22.2 | 32.9 | 67.5% |
| efficiency 0.88 | 39.6 | 47.9 | 82.7% |
| efficiency 0.95 | 54.4 | 62.3 | 87.4% |
| cycle cost 0 | 39.6 | 47.9 | 82.7% |
| cycle cost 5 | 19.3 | 29.7 | 65.0% |
| cycle cost 10 | 9.0 | 17.0 | 53.2% |

