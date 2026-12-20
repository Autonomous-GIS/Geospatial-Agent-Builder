## 2024 annual PM2.5 estimates

I interpolated PM2.5 at the 163 supplied locations using inverse-distance weighting (IDW) from 87 monitoring observations. The predicted values range from **4.395 to 9.196 µg/m³**. The prediction layer is:

- **Artifact:** `out_495587f37e`
- **File:** `/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Spatial_Modeling/Question_01/Manual Specilized Agent/20261112T142304Z_8ab56671/artifacts/20261112T142305_5ebf58ab/prediction_6d5c98fefa.gpkg`
- **CRS:** EPSG:5070
- **Fields:** `prediction`, `error_proxy`, `out_of_range`

The output contains the point geometries and predictions, but **does not include the source `location_id` field**. Match predictions back to the supplied locations by geometry, and verify a one-to-one match before attaching IDs.

### Spatial validation

I used five-fold geographic block cross-validation (50 km blocks, 25 km train/test buffer; 87 held-out observations total). Overall held-out scores, in µg/m³ unless noted:

| Metric | IDW | Mean baseline |
|---|---:|---:|
| MAE | 0.787 | 0.881 |
| RMSE | 1.012 | 1.136 |
| R² | 0.205 | — |

Per-fold results:

| Fold | Held out | IDW MAE | IDW RMSE | Baseline MAE |
|---|---:|---:|---:|---:|
| 1 | 18 | 0.806 | 0.932 | 0.608 |
| 2 | 18 | 0.975 | 1.301 | 1.184 |
| 3 | 17 | 0.857 | 1.092 | 1.247 |
| 4 | 17 | 0.708 | 0.912 | 0.746 |
| 5 | 17 | 0.573 | 0.707 | 0.615 |

IDW improved on the mean baseline overall, but it did not outperform the baseline MAE in folds 1 and 4. The exploratory residual spatial-autocorrelation diagnostic found Moran’s I = **0.144** (approximate two-sided permutation p = **0.02**, 99 permutations), suggesting residual spatial structure remains.

### Interpretation and limitations

This is a distance-based spatial interpolation, not a causal model. It does not account for emissions, weather, terrain, or directional transport. The prediction output flags **0** locations as outside the training target range. Its `error_proxy` is neighborhood-weighted spread, **not** a prediction interval or calibrated uncertainty estimate.

The monitor filename suggests 2024, but the data’s period, vintage, license, and custodian were not independently verified. Spatial holdout validation is not external or temporal validation. Kriging/variogram fitting is not available in this workflow; use a dedicated geostatistical solver if that is required.

### QA and records

The source monitoring and target-location layers, their EPSG:5070 reprojections, and the prediction layer passed geodata validation. The prediction file’s checksum matches its recorded provenance. Source rights and provenance remain unverified.

Model: `model_97a5cca06e` · Evaluation: `eval_035ea628a5` · CV folds: `fold_fca2adcead`
