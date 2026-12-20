## Assessment

**Candidate A is the better-supported provisional screening product in the area of disagreement.** The supplied products have the same 163 point locations and agree at 125 of them. At the remaining **38 points, Candidate B is exactly 2 µg/m³ higher** than A. Those changed points form a north–south band, within approximately **74.97°W–74.14°W and 39.72°N–44.04°N**. The pattern is consistent with a regional additive adjustment, but the supplied files do not establish whether that adjustment is intentional or a processing/version issue.

### Comparison with the supplied monitor records

I compared each monitor record with its nearest prediction point, using great-circle distances. Errors are prediction minus monitor value; positive bias indicates overprediction.

| Monitor comparison | n | Candidate A: bias / MAE / RMSE | Candidate B: bias / MAE / RMSE |
|---|---:|---:|---:|
| All monitor sites | 87 | +0.12 / 0.53 / 0.72 | +0.93 / 1.13 / 1.55 |
| Nearest prediction point is one of the changed points | 35 | +0.16 / 0.67 / 0.89 | +2.16 / 2.16 / 2.33 |
| Nearest prediction point is unchanged | 52 | +0.09 / 0.44 / 0.58 | +0.09 / 0.44 / 0.58 |

For the 35 monitor records matched to changed points, A was closer at 32 sites and B at 3. A four-nearest-point, inverse-distance-weighted sensitivity check gave the same overall ranking: A’s MAE/RMSE were **0.55/0.71**, compared with **1.05/1.43** for B.

These figures use the units implied by the field names, µg/m³. I checked the saved comparison tables against the supplied GeoPackages; the point-difference counts and reported nearest-point metrics reproduce.

### Qualification and recommendation

Treat this as a **conditional comparison, not definitive validation**. Prediction points are spaced about 33 km apart; the nearest point is a median 18 km from a monitor and up to 45.5 km away. The files do not establish the prediction periods, monitor averaging window, product provenance, or whether the monitors were used to develop either candidate. The monitor file’s “2024” designation is in its filename, not a documented measurement-period field.

For screening, use **Candidate A provisionally in the disagreement band**, flag that band for review, and retain B as an unresolved alternative rather than averaging the two. Before final release, confirm that both products target the same time period and quantity, establish whether the monitors are independent of model development, and ask the producer to explain B’s regional +2 shift. The products are identical outside the changed points.

### Supporting artifacts

Saved in Workspace:

- `pm25_disagreement_diagnostic.png` — pointwise difference and nearest-point residual maps
- `pm25_candidate_point_differences.csv` — point-by-point candidate values and differences
- `pm25_monitor_nearest_comparison.csv` — monitor matches, distances, predictions, and residuals
- `pm25_disagreement_summary.json` — summary metrics and checks
- `skill_task_state.json` — methods, evidence, limitations, and validation status
