## Defensible assessment

The products agree at most prediction locations. **Candidate B is exactly 2 µg/m³ higher than Candidate A at 38 of 163 locations; the other 125 locations agree.** The changed locations form a localized eastern band. The supplied evidence does not explain the offset’s cause.

If an interim choice is required for screening, **Candidate A is better supported by the available monitor comparison**. That comparison is coarse and conditional, however; it does not establish that A is accurate enough for regulatory, health, or other consequential use.

### Evidence

- Both candidate files contain 163 point features with the same location IDs and coordinates. Their prediction fields are named `predicted_ug_m3`.
- All 38 differing points have B − A = **+2 µg/m³**. They span approximately **−74.966 to −74.138 longitude** and **39.724 to 44.039 latitude**.
- The monitor file contains 87 point features with a `pm25_ug_m3` field. In a screening comparison assigning each monitor its nearest prediction point, the 53 monitors within the prediction points’ approximate convex hull gave:

| Nearest-point screening metric | Candidate A | Candidate B |
|---|---:|---:|
| Bias (µg/m³) | +0.08 | +0.57 |
| MAE (µg/m³) | 0.51 | 0.85 |
| RMSE (µg/m³) | 0.72 | 1.33 |

For the 13 of those monitors whose nearest prediction point is in the changed band, A’s MAE was **0.85 µg/m³**, compared with **2.27 µg/m³** for B. This supports preferring A provisionally, but those are monitor-to-nearest-point comparisons—not direct predictions at monitor locations.

### Limits and recommended action

The prediction products are **points, not rasters**. The median nearest-point distance for monitors within the approximate hull was about **12.5 km**; across all monitors the maximum was about **44.9 km**. The hull is only a rough geometric support diagnostic, not a supplied coverage boundary. The files also do not establish the products’ averaging periods, the monitor values’ temporal definition, whether monitors were used to create either product, or the candidates’ model lineage and uncertainty. The filename identifies the monitor file as “2024 eligible,” but that alone does not establish temporal comparability.

The localized, uniform offset is consistent with a candidate-specific adjustment or processing difference, but its cause cannot be determined from these files. **Do not average the candidates to resolve it.** Before formal selection or consequential use, obtain their lineage and temporal definitions, check whether the monitors are independent and period-matched, and evaluate predictions at monitor locations using a method appropriate to the products’ spatial support.

### Analysis files

- [Point-by-point candidate differences](pm25_candidate_point_differences.csv)
- [Nearest-monitor screening results](pm25_nearest_monitor_screening.csv)
- [Analysis record](skill_task_state.json)
