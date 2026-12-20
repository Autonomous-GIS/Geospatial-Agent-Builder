**The 2024, 8-neighbor IDW surface shows modest predictive skill at the 18 withheld monitoring sites—not enough to establish reliability across unsampled locations.** It performed somewhat better than a constant training-site-mean prediction, but errors were material relative to the variation in the withheld observations.

### Withheld observations

The supplied files contain 69 training sites and 18 withheld sites, with no site-ID overlap. Comparing the withheld 2024 annual PM₂.₅ observations with the raster values in the cells containing those sites gave:

- **MAE:** 0.71 µg/m³; **RMSE:** 0.81 µg/m³
- **Mean error (prediction − observation):** +0.37 µg/m³, an overall overprediction
- **R²:** 0.30; median absolute error: 0.61 µg/m³
- Absolute error exceeded 0.5 µg/m³ at 11 sites and 1.0 µg/m³ at 4 sites

A constant prediction equal to the training-site mean had MAE 0.78 µg/m³ and RMSE 1.00 µg/m³ on these sites. The IDW surface did better, but the improvement was limited. Whether these errors are acceptable depends on the intended use; no tolerance or decision threshold was supplied.

### Spatial coverage and inference

All 18 withheld sites fall within the training sites’ convex hull, consistent with the raster’s stated screening support. But coverage within a hull does not mean every location is well supported: the nearest training site was over 25 km away for 7 withheld sites and over 50 km away for 2, with a maximum distance of about 121 km. The sites span New Jersey, New York, and Pennsylvania, but the holdout is small and unevenly distributed.

The files do not document whether withholding was spatially blocked. Thus, although the withheld IDs are separate, this test does not establish that the sites are geographically independent of training sites or representative of places without monitors. It supports **cautious, screening-level interpretation within the covered region**, not broad claims of accuracy throughout unsampled areas or beyond the training footprint. It also does not validate other years or daily PM₂.₅ conditions. The raster has approximately 2.26-km cells; reported comparisons use the containing-cell value, not an exact point-level IDW prediction.

Per-site comparisons are in `workspace/withheld_site_validation.csv`; the analysis record is in `workspace/skill_task_state.json`.
