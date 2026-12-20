## Sensitivity summary

I compared IDW distance-decay powers **1, 2, and 3** using the same five geographic block holdouts. **Held-out accuracy changed only modestly:** power 1 had the lowest MAE, while power 2 had the lowest RMSE—by a negligible margin over power 1. On the 163 study points, the *range of predicted values* widened as the power increased. That indicates some sensitivity in the extremes, but it is **not** a measure of the typical point-by-point change: the available outputs do not provide paired differences across settings.

### Spatial holdout performance

Scores are in **µg/m³**. Validation used 87 monitor observations, 20 geographic blocks, 100 km block width and a 20 km train/test buffer.

| IDW power | MAE | RMSE | R² | Mean-baseline MAE / RMSE |
|---:|---:|---:|---:|---:|
| 1 | 0.840 | 1.068 | 0.114 | 0.895 / 1.161 |
| 2 | 0.858 | 1.069 | 0.113 | 0.895 / 1.161 |
| 3 | 0.880 | 1.087 | 0.082 | 0.895 / 1.161 |

All three configurations beat the overall mean baseline on MAE and RMSE, though performance varied by held-out region. Per-fold **MAE / RMSE**:

| Fold | Power 1 | Power 2 | Power 3 | Baseline MAE |
|---:|---:|---:|---:|---:|
| 1 | 0.703 / 0.832 | 0.782 / 0.898 | 0.872 / 0.995 | 0.715 |
| 2 | 0.757 / 1.032 | 0.767 / 1.036 | 0.764 / 1.033 | 0.693 |
| 3 | 1.084 / 1.369 | 1.092 / 1.376 | 1.105 / 1.395 | 1.150 |
| 4 | 0.842 / 1.079 | 0.852 / 1.039 | 0.870 / 1.032 | 0.829 |
| 5 | 0.826 / 0.971 | 0.808 / 0.938 | 0.796 / 0.928 | 1.110 |

### Predicted-value ranges on the study points

| IDW power | Minimum–maximum | Range width |
|---:|---:|---:|
| 1 | 4.97–8.66 | 3.69 |
| 2 | 4.40–9.20 | 4.80 |
| 3 | 4.09–9.35 | 5.25 |

Thus, from power 1 to 3, the reported minimum is lower by about **0.87 µg/m³** and the maximum higher by about **0.69 µg/m³**. These are changes in the across-point extrema; they do **not** establish how much an individual location’s estimate changes.

### Diagnostics and limits

The exploratory residual Moran’s I was positive for each setting (power 1: **0.313**, power 2: **0.267**, power 3: **0.230**; approximate two-sided permutation p = **0.01**, 99 permutations). This suggests remaining spatial structure in the errors; it is not a formal uncertainty interval or a basis by itself for choosing a power. Held-out R² is low, and fold results show that performance is not uniformly better than the baseline.

These are **IDW interpolations**, not kriging: this workflow does not fit variograms or provide process-based prediction intervals. Its neighborhood-spread output is not a prediction interval. The source filename contains “2024,” but the time period and averaging interval are unverified, so these estimates should not be interpreted as a particular annual or short-term PM₂.₅ measure. Source rights, custodian and vintage are also unverified.

### Files and QA

Predictions on the 163 study points were generated and passed geospatial validation:

- Power 1: model `model_bf24c1e7f2`; prediction `out_5601ff798e`
- Power 2: model `model_8f7ba1e0f8`; prediction `out_92ec325358`
- Power 3: model `model_23954b145d`; prediction `out_66d93a4a94`

The prediction summaries reported no values outside the training target range. The main practical conclusion is that **the choice among powers 1–3 has little effect on overall block-holdout error, but higher powers produce a wider spread in predicted extremes**.
