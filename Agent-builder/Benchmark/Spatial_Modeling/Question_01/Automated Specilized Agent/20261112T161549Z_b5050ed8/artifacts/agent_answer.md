Estimated 2024 annual PM₂.₅ at the 163 supplied locations using a Gaussian-process spatial interpolation of the 87 monitor values. Estimates average **6.16 µg/m³** (median **6.01**, range **4.69–8.04 µg/m³**). The fitted model combines a linear spatial component with a Matérn spatial covariance.

| Location | Estimate (µg/m³) |
|---|---:|
| G0000 | 7.23 |
| G0001 | 6.96 |
| G0002 | 6.62 |
| G0003 | 6.32 |
| G0004 | 6.17 |
| G0005 | 7.13 |
| G0006 | 7.30 |
| G0007 | 6.84 |

**Spatially clustered validation** gave MAE **0.82 µg/m³** and RMSE **1.02 µg/m³**. This was a modest improvement over inverse-distance weighting (MAE **0.83**, RMSE **1.05**). The spatial-validation folds were uneven, so these scores are a limited performance check, not a guarantee for individual locations.

- [All estimates and uncertainty fields (CSV)](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Spatial_Modeling/Question_01/Automated%20Specilized%20Agent/20261112T161549Z_b5050ed8/artifacts/workspace/pm25_2024_target_estimates.csv)
- [Estimates with point geometries (GeoPackage)](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Spatial_Modeling/Question_01/Automated%20Specilized%20Agent/20261112T161549Z_b5050ed8/artifacts/workspace/pm25_2024_target_estimates.gpkg)
- [Model and validation diagnostics (JSON)](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Spatial_Modeling/Question_01/Automated%20Specilized%20Agent/20261112T161549Z_b5050ed8/artifacts/workspace/pm25_2024_estimation_diagnostics.json)

The CSV includes model-based predictive standard deviations and approximate 95% bounds. Those bounds should be treated cautiously: nominal 95% intervals covered about **92%** of held-out monitors in spatial validation. The nearest monitor is a median **38 km** from a target (maximum **113 km**).

The supplied fields identify the monitor values as `pm25_ug_m3`, and the filename indicates 2024, but they do not document annual aggregation or completeness rules. These estimates therefore assume the supplied values represent the intended 2024 annual site measurements; they use location alone and do not account for meteorology, emissions, or other explanatory data.
