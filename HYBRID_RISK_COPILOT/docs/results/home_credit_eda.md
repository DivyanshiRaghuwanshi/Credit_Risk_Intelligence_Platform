# EDA: home_credit_future_dpd_labels.csv

Rows: 356255  \n+Columns: 92  

## Target

Detected target column: **TARGET**

![target distribution](docs\results\target_distribution.png)

## Missingness

![missingness](docs\results\missingness_top.png)

## Correlations

![correlations](docs\results\corr_heatmap.png)

## Notes

- Summary CSV and numeric stats saved under `data/processed/`.

## Business Insights (top 5)

- **Default prevalence is moderate (~8%).** The `TARGET` rate is ~8.1%, so the dataset is imbalanced and modeling should use class-weighting, resampling, or appropriate evaluation metrics (AUC, PR-AUC).
- **Severe future delinquencies are rare (<1%).** Flags like `FUTURE_DPD30/60/90` and `FUTURE_DEFAULT_90_FLAG` occur at <1%, so the problem includes rare-event detection requirements and careful thresholding.
- **Income and credit amounts are heavily right-skewed.** `AMT_INCOME_TOTAL` and `AMT_CREDIT` show large max values and means >> medians — apply log transforms or winsorization and treat extreme outliers.
- **External credit scores have substantial missingness.** `EXT_SOURCE_1` is present for only ~45% of rows while `EXT_SOURCE_2/3` are more complete — imputation strategies or alternate features will be needed for robust models.
- **Past DPD contains extreme outliers.** Fields like `past_dpd_max` and `dpd_at_obs` include very large values (likely data errors); cap/winsorize or filter before training.

