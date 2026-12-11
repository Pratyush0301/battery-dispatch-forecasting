# Final evaluation: FINAL: 2020-01 to 2020-09, models trained on 2015-2019

## DK_1 (main): 270 complete days, EUR per MW per day

| forecast | MAE | RMSE | spread captured | cheap-hour hit | dear-hour hit |
|---|---|---|---|---|---|
| naive_yesterday | 9.75 | 14.27 | 0.615 | 0.44 | 0.49 |
| naive_last_week | 10.69 | 14.77 | 0.674 | 0.50 | 0.52 |
| naive_mean_24_168 | 8.79 | 12.01 | 0.707 | 0.50 | 0.55 |
| lgbm_q50 | 8.51 | 11.73 | 0.633 | 0.47 | 0.51 |
| lgbm_scaled | 10.32 | 13.53 | 0.633 | 0.47 | 0.51 |

Rolling 80% interval coverage after warm-up: 76.2%.

| policy | mean/day | per year | share of perfect foresight |
|---|---|---|---|
| perfect_foresight | 51.9 | 18,934 | 100.0% |
| lp_lgbm_scaled | 30.4 | 11,086 | 58.5% |
| lp_lgbm_plain | 28.2 | 10,285 | 54.3% |
| lp_naive_mean_24_168 | 37.4 | 13,659 | 72.1% |
| lp_naive_yesterday | 31.9 | 11,657 | 61.6% |
| rule_yesterday | 20.3 | 7,403 | 39.1% |
| do_nothing | 0.0 | 0 | 0.0% |

- LP on scaled LightGBM minus simple rule: +10.1 per day (+3,683 per year), 95% CI +6.0 to +15.2
- LP on scaled LightGBM minus LP on naive average: -7.0 per day (-2,573 per year), 95% CI -10.0 to -3.9
- LP on naive average minus simple rule: +17.1 per day (+6,256 per year), 95% CI +12.7 to +22.0
- perfect foresight minus LP on scaled LightGBM: +21.5 per day (+7,848 per year), 95% CI +18.1 to +24.6

Mean daily revenue by month:

| month | perfect_foresight | lp_lgbm_scaled | lp_naive_mean_24_168 | rule_yesterday |
|---|---|---|---|---|
| 2020-01 | 24.1 | 7.8 | 6.9 | 7.6 |
| 2020-02 | 43.5 | 26.7 | 23.4 | 15.4 |
| 2020-03 | 54.9 | 26.5 | 34.8 | 16.0 |
| 2020-04 | 55.4 | 23.0 | 41.9 | 20.9 |
| 2020-05 | 42.7 | 18.1 | 30.3 | 16.8 |
| 2020-06 | 47.8 | 29.2 | 36.4 | 22.1 |
| 2020-07 | 52.5 | 28.0 | 35.9 | 21.0 |
| 2020-08 | 46.6 | 34.4 | 39.1 | 22.1 |
| 2020-09 | 99.7 | 79.5 | 87.8 | 40.3 |

LP on scaled LightGBM loses money on 11.1% of days.

Sensitivity of the scaled-LightGBM plan (frozen forecast, other battery settings):

| setting | revenue/day | perfect | share |
|---|---|---|---|
| 1 h duration | 16.6 | 29.3 | 56.7% |
| 2 h duration | 30.4 | 51.9 | 58.5% |
| 4 h duration | 45.0 | 78.2 | 57.5% |
| efficiency 0.8 | 20.0 | 43.3 | 46.1% |
| efficiency 0.88 | 30.4 | 51.9 | 58.5% |
| efficiency 0.95 | 40.3 | 60.1 | 67.1% |
| cycle cost 0 | 30.4 | 51.9 | 58.5% |
| cycle cost 5 | 13.7 | 36.4 | 37.7% |
| cycle cost 10 | 4.1 | 25.4 | 16.0% |

## GB_GBN (robustness): 271 complete days, GBP per MW per day

| forecast | MAE | RMSE | spread captured | cheap-hour hit | dear-hour hit |
|---|---|---|---|---|---|
| naive_yesterday | 6.11 | 9.69 | 0.745 | 0.57 | 0.63 |
| naive_last_week | 6.39 | 9.89 | 0.807 | 0.62 | 0.64 |
| naive_mean_24_168 | 5.40 | 8.21 | 0.843 | 0.65 | 0.68 |
| lgbm_q50 | 5.14 | 8.26 | 0.880 | 0.66 | 0.70 |
| lgbm_scaled | 5.14 | 8.26 | 0.880 | 0.66 | 0.70 |

Rolling 80% interval coverage after warm-up: 76.6%.

| policy | mean/day | per year | share of perfect foresight |
|---|---|---|---|
| perfect_foresight | 53.2 | 19,416 | 100.0% |
| lp_lgbm_scaled | 38.7 | 14,116 | 72.7% |
| lp_lgbm_plain | 38.7 | 14,116 | 72.7% |
| lp_naive_mean_24_168 | 40.8 | 14,901 | 76.7% |
| lp_naive_yesterday | 35.1 | 12,811 | 66.0% |
| rule_yesterday | 28.5 | 10,392 | 53.5% |
| do_nothing | 0.0 | 0 | 0.0% |

- LP on scaled LightGBM minus simple rule: +10.2 per day (+3,724 per year), 95% CI +7.5 to +13.0
- LP on scaled LightGBM minus LP on naive average: -2.2 per day (-785 per year), 95% CI -3.9 to -0.7
- LP on naive average minus simple rule: +12.4 per day (+4,509 per year), 95% CI +10.1 to +14.7
- perfect foresight minus LP on scaled LightGBM: +14.5 per day (+5,300 per year), 95% CI +12.6 to +17.0

Mean daily revenue by month:

| month | perfect_foresight | lp_lgbm_scaled | lp_naive_mean_24_168 | rule_yesterday |
|---|---|---|---|---|
| 2020-01 | 50.1 | 37.9 | 39.0 | 32.3 |
| 2020-02 | 64.8 | 50.3 | 51.2 | 34.6 |
| 2020-03 | 69.9 | 55.1 | 52.7 | 36.8 |
| 2020-04 | 54.5 | 31.7 | 35.0 | 20.2 |
| 2020-05 | 49.8 | 26.2 | 37.7 | 24.1 |
| 2020-06 | 38.5 | 25.4 | 28.2 | 17.0 |
| 2020-07 | 32.1 | 21.8 | 23.8 | 15.9 |
| 2020-08 | 41.5 | 33.1 | 33.0 | 25.6 |
| 2020-09 | 79.9 | 68.3 | 68.4 | 50.5 |

LP on scaled LightGBM loses money on 0.0% of days.

Sensitivity of the scaled-LightGBM plan (frozen forecast, other battery settings):

| setting | revenue/day | perfect | share |
|---|---|---|---|
| 1 h duration | 21.4 | 30.6 | 69.9% |
| 2 h duration | 38.7 | 53.2 | 72.7% |
| 4 h duration | 58.5 | 77.8 | 75.2% |
| efficiency 0.8 | 27.0 | 41.5 | 65.0% |
| efficiency 0.88 | 38.7 | 53.2 | 72.7% |
| efficiency 0.95 | 51.4 | 64.9 | 79.3% |
| cycle cost 0 | 38.7 | 53.2 | 72.7% |
| cycle cost 5 | 23.5 | 35.8 | 65.7% |
| cycle cost 10 | 14.8 | 23.9 | 61.7% |

