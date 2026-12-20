# Coconino County developed-land denominator check

**Result.** Developed land-cover classes 21–24 cover 535,453 valid cells (481.9077 km²). The percentage is **0.997503%** using all 53,679,359 valid mapped cells, including water, and **0.998660%** using 53,617,137 nonwater valid cells. Excluding 62,222 mapped water cells raises the result by **0.001158 percentage points**.

**Recommendation.** For a measure explicitly intended to describe developed share of *nonwater land*, use the nonwater-valid denominator. It avoids dilution by mapped water. Retain the all-valid result only when the intended denominator is all mapped surface, water included. In this county the difference is small because mapped water is a small share of valid cells.

**Method and scope.** The numerator is the count of land-cover codes 21, 22, 23, and 24; water is code 11 and nodata is code 0. Both percentages use the same numerator and the land-cover raster's 30 m cells (area computed from its projected CRS, EPSG:5070). County cells are included by pixel-center location; valid cells are restricted by the raster validity mask and nonzero class code. Values describe mapped land-cover classes, not directly measured impervious area or building footprint area. See `denominator_check.csv` for counts and area equivalents.
