# King County land-cover coverage audit

## Result

The rasterized King County, Washington footprint (county GEOID **53033**) contains **6,358,059** 30 m cells (5,722.25 km²). Grouped coverage is: developed **1,594,792** cells (25.08%); open water **220,346** (3.47%); other land cover **4,542,921** (71.45%); missing **0** (0.00%). All county raster cells have valid coverage in these inputs.

Developed land is **25.08%** of all valid coverage (water included), versus **25.98%** of valid nonwater land. Excluding water increases the reported developed share by **0.90 percentage points**; the nonwater denominator is the more appropriate land-only comparison, while the all-valid figure is useful for a whole-footprint accounting.

## Method and caveats

NLCD-style classes 21–24 are grouped as developed; class 11 is open water; classes 12, 31, 41–43, 52, 71, 81–82, 90, and 95 are other land cover; 0 is missing/no data. Areas use the raster's equal-area CRS and nominal cell area. County cells are selected by pixel center, so counts/areas are raster estimates and need not exactly match a vector-derived county area. This is a categorical summary, not an assessment of classification accuracy or date-specific land-use change.
