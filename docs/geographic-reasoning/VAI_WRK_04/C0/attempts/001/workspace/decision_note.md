# Centre County developed-land reconciliation

**Decision:** Use the direct county-footprint statistic as the county estimate and retain the tract results for tract-level reporting. The sum of tract developed area differs from the county result by **+3,315 developed raster cells** (+2.9835 km²; +1.156% of the direct county estimate). This is the measured reconciliation residual; it has not been allocated to tracts.

The direct county result is **286,782 developed cells = 258.1038 km² (63,778.8 acres)**. Developed land is 8.93% of valid raster-cell area. Per-tract values, plus direct-county and summed-tract rows, are in `tract_reconciliation.csv`.

**Method and interpretation:** Centre County is selected by GEOID 42027 and Pennsylvania tracts by FIPS 42/027. Polygons are transformed from EPSG:4326 into the raster CRS (EPSG:5070); pixel centers determine inclusion (`all_touched=False`). Each pixel contributes 900 m². NLCD-style classes 21–24 (developed open space through high intensity) are treated as developed; class 0/nodata is excluded from valid-area denominators. Percent is developed area divided by valid raster-cell area, not a population or parcel metric.

The input county polygon and tract union are not coterminous: their symmetric difference is 137.21 km² (county outside tract union 74.14 km²; tract union outside county 63.07 km²). Thus the residual reflects material source-boundary disagreement as well as raster-cell allocation; it should not be interpreted as a summation error or corrected by reallocating area. The direct county mask is retained for county reporting, and tract results remain tied to their supplied polygons. `analysis.py` reproduces the calculation from the supplied read-only inputs.
