# Battery dispatch on the tune period (2018-2019)

Battery: 1.0 MW / 2.0 MWh, round-trip efficiency 0.88, starts and ends each day at 50%, cycle cost 0.0 per MWh. Revenue is per MW of power per day, on realised prices; annual figures are daily means x 365. These are stated assumptions, not a real asset.

## DK_1 (main), 721 days, EUR per MW per day

| policy | mean/day | per year | share of perfect foresight |
|---|---|---|---|
| perfect_foresight | 38.8 | 14,170 | 100.0% |
| lp_lgbm | 18.5 | 6,743 | 47.6% |
| lp_naive_mean_24_168 | 23.9 | 8,742 | 61.7% |
| lp_naive_yesterday | 19.0 | 6,926 | 48.9% |
| rule_yesterday | 16.2 | 5,913 | 41.7% |
| do_nothing | 0.0 | 0 | 0.0% |

- LP on LightGBM forecast minus simple rule: +2.3 per day (+830 per year), 95% CI +0.7 to +4.1
- LP on LightGBM forecast minus LP on best naive forecast: -5.5 per day (-1,999 per year), 95% CI -7.3 to -4.0
- LP on best naive forecast minus simple rule (value of the optimiser alone): +7.7 per day (+2,828 per year), 95% CI +5.9 to +10.1
- perfect foresight minus LP on LightGBM (value of the remaining forecast error): +20.3 per day (+7,427 per year), 95% CI +18.4 to +22.4

Mean daily revenue by year:

| year | perfect_foresight | lp_lgbm | lp_naive_mean_24_168 | lp_naive_yesterday | rule_yesterday | do_nothing |
|---|---|---|---|---|---|---|
| 2018 | 38.4 | 18.3 | 22.9 | 18.9 | 16.8 | 0.0 |
| 2019 | 39.3 | 18.7 | 25.0 | 19.1 | 15.6 | 0.0 |

LP on LightGBM beats the simple rule on 49% of days; it loses money on 54 days (7%).

Shape of the planning prices (why forecast accuracy and revenue can disagree):

| series | mean daily max-min | mean discharge MWh/day |
|---|---|---|
| price | 26.6 | 3.02 |
| lgbm_q50 | 11.6 | 1.72 |
| naive_mean_24_168 | 24.3 | 3.10 |

## GB_GBN (robustness), 717 days, GBP per MW per day

| policy | mean/day | per year | share of perfect foresight |
|---|---|---|---|
| perfect_foresight | 62.6 | 22,838 | 100.0% |
| lp_lgbm | 47.8 | 17,452 | 76.4% |
| lp_naive_mean_24_168 | 46.8 | 17,067 | 74.7% |
| lp_naive_yesterday | 40.3 | 14,706 | 64.4% |
| rule_yesterday | 33.6 | 12,252 | 53.6% |
| do_nothing | 0.0 | 0 | 0.0% |

- LP on LightGBM forecast minus simple rule: +14.2 per day (+5,200 per year), 95% CI +12.6 to +16.0
- LP on LightGBM forecast minus LP on best naive forecast: +1.1 per day (+384 per year), 95% CI +0.4 to +1.6
- LP on best naive forecast minus simple rule (value of the optimiser alone): +13.2 per day (+4,816 per year), 95% CI +11.6 to +14.9
- perfect foresight minus LP on LightGBM (value of the remaining forecast error): +14.8 per day (+5,386 per year), 95% CI +13.5 to +16.1

Mean daily revenue by year:

| year | perfect_foresight | lp_lgbm | lp_naive_mean_24_168 | lp_naive_yesterday | rule_yesterday | do_nothing |
|---|---|---|---|---|---|---|
| 2018 | 69.4 | 52.6 | 51.8 | 44.7 | 37.6 | 0.0 |
| 2019 | 55.6 | 43.0 | 41.7 | 35.8 | 29.4 | 0.0 |

LP on LightGBM beats the simple rule on 83% of days; it loses money on 3 days (0%).

Shape of the planning prices (why forecast accuracy and revenue can disagree):

| series | mean daily max-min | mean discharge MWh/day |
|---|---|---|
| price | 36.3 | 3.92 |
| lgbm_q50 | 30.7 | 3.67 |
| naive_mean_24_168 | 34.6 | 3.85 |

