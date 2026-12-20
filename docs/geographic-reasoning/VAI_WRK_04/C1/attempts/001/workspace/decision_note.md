# Centre County developed-land reconciliation

**Definition and method.** Developed land is land-cover classes 21–24 (developed open space through high intensity). Pixel values are treated as categorical classes, and class 0 / raster NoData is excluded. Classify 30 m raster pixel centers against the county footprint and tracts clipped to that footprint; calculate area from the raster's projected pixel area. The direct county statistic is calculated independently from the county polygon. Tract raw totals are then multiplied proportionally by the direct-county/raw-tract sum ratio. This preserves tract shares and forces the adjusted tract sum to the direct county total; adjusted values can be fractional pixel equivalents.

- County direct developed area: **258.104 km²** (63,778.8 acres), **8.93%** of valid mapped county land.
- Sum of raw tract developed area: **256.436 km²** (284,929 pixel equivalents).
- Proportional reconciliation factor: **1.006503375**; reconciled tract sum residual: **0 pixel equivalents**.
- County valid mapped land: 3,211,251 pixels; 82,328 valid land pixels (2.56%) fall outside the rasterized clipped tract support. Of these, 1,853 pixels are developed.

**Interpretation.** The tract and county boundaries do not perfectly partition the county at raster-pixel-center scale, so raw totals are not expected to equal the independent county tally. Reconciliation is a proportional accounting adjustment, not a claim that omitted boundary pixels belong to any particular tract. Raw tract percentages use each tract's valid rasterized land pixels as denominator; adjusted estimates are area totals only and are not separately constrained to each tract's land area. Interpret with the support gap in mind. NoData is not treated as undeveloped. Results rely on the supplied raster's class coding and geography vintage.
