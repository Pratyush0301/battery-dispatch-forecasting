# Forecast results on the tune period (2018-2019, models trained on 2015-2017)

## DK_1 (main)

Tune period: 727 complete days.

| model | MAE | RMSE | spread captured | cheap-hour hit | dear-hour hit |
|---|---|---|---|---|---|
| naive_yesterday | 8.12 | 12.70 | 0.627 | 0.52 | 0.51 |
| naive_last_week | 9.75 | 14.46 | 0.722 | 0.56 | 0.55 |
| naive_mean_24_168 | 7.57 | 11.29 | 0.716 | 0.57 | 0.56 |
| lgbm_q50 | 7.64 | 11.03 | 0.731 | 0.61 | 0.54 |

Spread captured = realised (dearest 4 h minus cheapest 4 h) of the forecast's picks, divided by the same for the true prices. 1.0 would be perfect foresight.

MAE gain of LightGBM over naive_mean_24_168: -0.07 (95% CI -0.41 to 0.27, 7-day blocks).

Chosen on tune MAE: {'num_leaves': 63, 'n_estimators': 500, 'detrend': True}. Grid (all 8 configs):

| leaves | trees | detrend | MAE |
|---|---|---|---|
| 63 | 500 | True | 7.65 |
| 63 | 200 | True | 7.69 |
| 15 | 500 | True | 7.72 |
| 15 | 200 | True | 7.83 |
| 63 | 500 | False | 8.85 |
| 63 | 200 | False | 9.08 |
| 15 | 500 | False | 9.11 |
| 15 | 200 | False | 9.50 |

The grid was scored on the same period, so the LightGBM row is slightly optimistic.

Same days after the 20-day warm-up: raw quantile model covers 39.4%; rolling-error interval (last 90 days of own errors) covers **79.0%** with mean width 23.0.

Pinball loss: {'q10': 2.305085637004412, 'q50': 3.8175358977829497, 'q90': 2.542456998787694}. Nominal 80% interval (q10-q90) covers **39.7%**.

MAE by local hour: worst hour 19 (10.0), best hour 0 (6.1).

Top features by gain (median model): mean7 14%, load_fc 9%, load_fc_vs_week 9%, prev_min 7%, load_fc_day_mean 7%, price_l24 7%

## GB_GBN (robustness)

Tune period: 724 complete days.

| model | MAE | RMSE | spread captured | cheap-hour hit | dear-hour hit |
|---|---|---|---|---|---|
| naive_yesterday | 5.72 | 8.26 | 0.770 | 0.58 | 0.61 |
| naive_last_week | 6.39 | 9.20 | 0.809 | 0.61 | 0.64 |
| naive_mean_24_168 | 5.16 | 7.32 | 0.840 | 0.64 | 0.67 |
| lgbm_q50 | 4.93 | 6.99 | 0.860 | 0.66 | 0.69 |

Spread captured = realised (dearest 4 h minus cheapest 4 h) of the forecast's picks, divided by the same for the true prices. 1.0 would be perfect foresight.

MAE gain of LightGBM over naive_mean_24_168: 0.26 (95% CI 0.10 to 0.44, 7-day blocks).

Chosen on tune MAE: {'num_leaves': 15, 'n_estimators': 200, 'detrend': False}. Grid (all 8 configs):

| leaves | trees | detrend | MAE |
|---|---|---|---|
| 15 | 200 | False | 4.93 |
| 15 | 500 | False | 5.13 |
| 63 | 200 | False | 5.15 |
| 63 | 500 | False | 5.26 |
| 63 | 200 | True | 5.31 |
| 63 | 500 | True | 5.41 |
| 15 | 200 | True | 5.51 |
| 15 | 500 | True | 5.65 |

The grid was scored on the same period, so the LightGBM row is slightly optimistic.

Same days after the 20-day warm-up: raw quantile model covers 74.3%; rolling-error interval (last 90 days of own errors) covers **79.5%** with mean width 14.5.

Pinball loss: {'q10': 1.1578465769638513, 'q50': 2.4628648923860714, 'q90': 1.2992263628585972}. Nominal 80% interval (q10-q90) covers **74.2%**.

MAE by local hour: worst hour 17 (6.8), best hour 22 (3.6).

Top features by gain (median model): price_l24 45%, price_l168 33%, price_l48 4%, hour 3%, prev_mean 2%, load_fc 2%

