## Diagnosis

**The monitor comparison strongly favors `epa_2024_idw_8_neighbors.tif` at the sampled locations.** The alternative surface predicts higher PM2.5 there, on average, and has substantially larger errors. This supports using the IDW surface as the more defensible *screening estimate* for locations represented by the monitors—not as a verified or authoritative map for the whole region.

| Surface | Paired monitor samples | Excluded | Mean observed − modeled | MAE | RMSE |
|---|---:|---:|---:|---:|---:|
| IDW, 8 neighbors (`source_000`) | 63 | 6 | +0.004 µg/m³ | 0.046 µg/m³ | 0.121 µg/m³ |
| Candidate B (`source_002`) | 63 | 6 | −1.044 µg/m³ | 1.056 µg/m³ | 1.442 µg/m³ |

The near-zero IDW bias indicates little average bias at these sampled locations. Candidate B’s negative observed-minus-modeled bias indicates **overprediction** at the paired monitors. Its MAE and RMSE are also much larger. The join tool does not report why six sites were excluded, or provide a spatial breakdown of residuals, so these metrics do not establish where across the region the disagreement is greatest.

## Data and method limits

- The 69 monitor points are in EPSG:4326 and span approximately 39.36–44.39°N, 80.48–73.75°W. Their measurement field is `pm25_ug_m3`.
- Both prediction rasters are aligned, single-band EPSG:5070 rasters with identical bounds and missing-data masks: 43,766 valid cells and 24,306 missing cells each (about 64.3% valid coverage). The IDW raster ranges from 3.96 to 10.01; Candidate B from 4.63 to 12.01. Raster metadata does not independently verify units or dates.
- Filenames indicate 2024, but the files provide no verified acquisition/prediction date, monitor observation dates, or temporal alignment. Thus this comparison does **not** show that predictions correspond to the monitor averaging periods.
- The supplied methods table has two records and fields for method, neighbors, power, training and withheld-site counts, units, and support. Its contents could not be retrieved through the available inspection tools. The monitor dataset is named `training_sites`; therefore, these comparisons cannot be treated as independent validation unless the withheld-site assignments and monitor dates are confirmed. **Spatial or training-site agreement is not independent validation.**
- Both surfaces lack source/custodian, license, date, and accuracy provenance. The monitor layer also lacks verified provenance. Six sites were excluded from each comparison; the reason is not reported.

## Recommendation

For now, prefer the **8-neighbor IDW surface** for exploratory screening because it agrees much better with the supplied monitor readings. Do not interpret that as proof Candidate B is wrong throughout the study area: the comparison is point-based, temporally unverified, and not confirmed independent of model training. Before consequential use, obtain the methods table contents, clarify training versus withheld sites, verify units and dates/averaging periods, and evaluate both surfaces on a genuinely independent, time-matched validation sample.

## Outputs

Both monitor–surface comparisons were created and checksum-verified; each is marked `draft_not_for_compliance`.

- IDW comparison: `artifact_421f105b9a62` — [GeoPackage](/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Environmental_Science/Question_04/Manual%20Specilized%20Agent/20261112T140908Z_167c5a6d/artifacts/169cc2edc402/monitor_comparison_4bb11c47.gpkg)
- Candidate B comparison: `artifact_f97702a1868a` — [GeoPackage](/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Environmental_Science/Question_04/Manual%20Specilized%20Agent/20261112T140908Z_167c5a6d/artifacts/169cc2edc402/monitor_comparison_cf4cfef3.gpkg)

These are exploratory comparisons of monitor readings with raster samples. They do not establish personal exposure, population exposure, causality, or regulatory compliance.
