## 2024 PM₂.₅ screening map

![Screening interpolation at the supplied grid points](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Spatial_Modeling/Question_03/Automated%20Specilized%20Agent/20261112T161549Z_b5050ed8/artifacts/workspace/pm25_2024_screening_map.png)

The highest estimate is **9.16 µg/m³** at 40.079°N, 76.129°W. Other high grid-point estimates are **8.88 µg/m³** at 40.084°N, 74.966°W and **8.09 µg/m³** at 40.434°N, 76.524°W. Overall, the highest estimates are in the southern/east-central part of the supplied region. Across the 163 grid points, estimates range from **4.61 to 9.16 µg/m³** (median **6.26 µg/m³**).

I interpolated from 87 supplied monitor points using geodesic inverse-distance weighting (power 2, 20 nearest monitors). The map estimates **only the supplied grid locations**. In exploratory five-fold geographic-cluster holdout testing, MAE was **0.72 µg/m³** and RMSE **0.95 µg/m³**. This is a diagnostic, not independent validation: the IDW settings were explored on the same folds, and held-out locations were a median 122 km from training monitors. The supplied files do not document the PM₂.₅ averaging statistic or completeness criteria, and the interpolation does not provide prediction intervals; treat it as a screening estimate, not a regulatory or compliance surface.

- [Grid-point estimates (CSV)](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Spatial_Modeling/Question_03/Automated%20Specilized%20Agent/20261112T161549Z_b5050ed8/artifacts/workspace/pm25_2024_screening_estimates.csv)
- [Validation summary (CSV)](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Spatial_Modeling/Question_03/Automated%20Specilized%20Agent/20261112T161549Z_b5050ed8/artifacts/workspace/pm25_2024_screening_validation.csv)
