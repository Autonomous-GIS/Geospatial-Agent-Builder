**Within an IDW screening model, estimates are moderately sensitive to local-neighborhood settings.** I tested 15 combinations of distance power (1–3) and number of nearest monitors (4, 8, or 12), using power 2 with 8 neighbors as the reference.

| Sensitivity measure | Result |
|---|---:|
| Average spread across settings at a grid point | **0.40 µg/m³** |
| 95th-percentile spread | **0.87 µg/m³** |
| Largest spread at any grid point | **1.23 µg/m³** |
| Average absolute difference from the reference, across grid points and settings | **0.11 µg/m³** |
| Grid-wide mean across local settings | **6.09–6.34 µg/m³** |

Leave-one-monitor-out errors were similar across these settings: MAE ranged from **0.74 to 0.79 µg/m³**, and RMSE from **0.92 to 0.98 µg/m³**. That check is a useful comparison, but not proof of out-of-area accuracy: leaving out one monitor at a time may be optimistic when nearby monitors are spatially dependent.

These results use the supplied 163-point grid and 87 monitor observations, with distances calculated as great-circle distances. They are **conditional on IDW**; I don’t have evidence that IDW is the study’s original model, and this analysis does not test sensitivity to other interpolation methods. The monitor file is labeled 2024, but its averaging period is not specified in the available fields. Support is also uneven: the median grid point is about **38 km** from its nearest monitor, and the 95th-percentile distance is about **91 km**. The setting-to-setting spread is not a confidence interval.

The outputs include per-location predictions and local-setting spread, plus leave-one-monitor-out results:

- [Grid estimates and sensitivity (GeoPackage)](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Spatial_Modeling/Question_02/Automated%20No-Policy%20Specilized%20Agent/20261113T203506Z_7f225fdb/artifacts/workspace/pm25_idw_sensitivity.gpkg)
- [IDW settings and validation results (CSV)](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Spatial_Modeling/Question_02/Automated%20No-Policy%20Specilized%20Agent/20261113T203506Z_7f225fdb/artifacts/workspace/pm25_idw_sensitivity_cv.csv)
