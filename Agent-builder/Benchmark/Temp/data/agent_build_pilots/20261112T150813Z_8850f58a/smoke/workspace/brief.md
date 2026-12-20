# Household connection coverage — cartographic brief

## What the map shows
Coverage is calculated per zone as **connected households ÷ eligible households × 100**. The six fictional zones and household counts are synthetic; the supplied geometry is a schematic arrangement, not real geography. No observation date is supplied. Percentages are: **A 30%, B 80%, C 0%, F 50%**. B is highest among computable zones; C has a valid zero (0 connected of 100 eligible).

## Missing and undefined values
The CSV leaves `coverage_pct` blank where a percentage cannot be calculated; a blank is **not zero**. D has 0 eligible households, so its denominator is zero and coverage is undefined even though its connected count is also zero. E has 100 eligible households but its connected-household count is missing (`null`), so coverage is unknown. The map uses separate hatch patterns and labels for these two cases; C's measured 0% is shown on the numeric color scale.

## Cartographic choices and limits
Polygons retain the supplied schematic grid and are filled with a sequential, perceptually ordered scale anchored to 0–100%. No-data states are patterned rather than assigned numeric colors. Equal-sized schematic polygons make zone comparison simple here, but the map does not show within-zone variation, real-world location, population distribution, or individual household risk. These synthetic values support only a comparison of the supplied zones; they should not be interpreted as real service coverage.

**Source:** supplied `areas.geojson` and accompanying `README.txt`. **Measure:** zone-level household percentage; counts are synthetic. **Outputs:** `coverage_map.png` and `coverage.csv`.
