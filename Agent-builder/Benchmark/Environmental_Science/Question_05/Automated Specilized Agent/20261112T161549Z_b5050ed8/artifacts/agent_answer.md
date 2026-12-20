## Assessment

The surface has **moderate predictive skill at the withheld monitoring sites**, but the evidence supports its use as a **screening interpolation**, not as a precise estimate at every unsampled location.

The supplied metadata describes the raster as 2024 annual AQS PM₂.₅ IDW (8 neighbors, power 2), based on 69 training sites, with 18 sites withheld. The site IDs are unique and disjoint between the two files. I compared each withheld observation with the prediction in the raster cell containing that site; all 18 cells had valid values. The raster is in EPSG:5070 with cells about 2.26 km across.

| Heldout comparison | Result |
|---|---:|
| Mean signed error (prediction − observation) | **+0.37 µg/m³** |
| Mean absolute error | **0.71 µg/m³** |
| Root mean squared error | **0.81 µg/m³** |
| R² | **0.30** |
| Sites overpredicted / underpredicted | **12 / 6** |

Four sites had absolute errors greater than 1 µg/m³. For context, a constant prediction equal to the training-site mean had MAE 0.78 and RMSE 1.00 µg/m³, so IDW did better than that simple reference, but its advantage is modest.

### What the test covers—and doesn’t

The withheld observations averaged 6.60 µg/m³ and ranged from 5.09 to 8.91 µg/m³, a narrower range than the training observations (3.96–10.08 µg/m³). Thus, the test provides little evidence about performance at concentration extremes.

All 18 withheld sites are within the training-site convex hull, the raster’s stated support. Their nearest training site was a median 14.1 km away (range 1.4–121 km); 10 of 18 were within 20 km. This tests withheld **monitoring sites within the supported region**, but does not establish spatially independent validation: the split’s selection procedure is undocumented, and proximity to training sites may make some predictions easier.

**Conclusion:** The results support cautious, approximate use within the monitored region and for conditions comparable to these 2024 sites. They do **not** establish accuracy at arbitrary unsampled locations, outside the training hull, or at sub-cell scales. The comparison is also between point monitors and 2.26-km raster cells, and the supplied files do not document monitor completeness or provide prediction uncertainty. Spatially blocked validation and independent observations in sparsely monitored areas would be needed for stronger claims.

The site-level comparisons and coverage map are saved in Workspace as `withheld_site_validation.csv` and `pm25_withheld_coverage.png`.
