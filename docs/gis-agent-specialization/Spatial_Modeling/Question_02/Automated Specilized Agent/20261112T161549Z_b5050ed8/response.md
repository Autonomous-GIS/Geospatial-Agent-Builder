**Within a simple IDW interpolation, the grid-point average is fairly insensitive to tuning, but individual locations can be more sensitive.** No original model specification or estimates were supplied, so this assesses a transparent screening model rather than the sensitivity of a previously fitted model.

I used the 87 monitor locations and 163 grid points in the supplied files. The monitor file is labeled 2024, but its temporal aggregation details are not provided. I varied IDW power (\(p=1,2,3\)) and the number of nearest monitors (\(k=4,8,12\)); distances were calculated using the haversine great-circle formula.

- For a reference setting of **\(p=2, k=8\)**, predictions range from **4.40 to 9.20 µg/m³**. Their unweighted mean across the 163 grid points is **6.20 µg/m³**.
- Across all nine settings, the **median pointwise range** is **0.36 µg/m³**; the 90th percentile is **0.70**, and the maximum is **1.23**. About **26%** of locations vary by at least **0.5 µg/m³**, and about **2%** by at least **1.0**.
- The unweighted grid-point mean ranges from **6.09 to 6.34 µg/m³** across settings.
- In geographic-cluster holdout validation, RMSE ranged from **0.97 to 1.08 µg/m³** and MAE from **0.72 to 0.86**. Leave-one-out RMSE was **0.92–0.98 µg/m³**. The geographic clusters were uneven in size, so these are diagnostic comparisons rather than definitive performance estimates.

**Bottom line:** tuning has a modest effect on the grid-point average, but local estimates are not uniformly robust. The nearest monitor is a median **38 km** from a grid point, and is at least **80 km** away for 10% of grid points. The setting ranges are not confidence intervals; they do not capture total prediction uncertainty. This analysis also does not compare IDW with kriging or covariate-based model families, and the grid-point average is not an area- or population-weighted estimate.

Artifacts are available in Workspace: `pm25_idw_sensitivity.gpkg` (grid summary), `pm25_idw_predictions_by_setting.csv` (all predictions), and `pm25_idw_validation.csv` (validation metrics).
