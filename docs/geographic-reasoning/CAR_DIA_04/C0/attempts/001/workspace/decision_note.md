# Decision note: poverty-rate classification

## Method and map choice
The map assigns tracts using the unrounded rate: below-poverty estimate divided by the ACS poverty-universe estimate, multiplied by 100. It uses Pima County tract geometries (Arizona county FIPS 019), joined by 11-digit tract GEOID. The mapped classes are below 10%, 10–under 20%, 20–under 30%, and 30% or higher. Keeping the rate unrounded for class assignment avoids boundary changes caused only by display precision.

## Rounding assessment
Whole-percent rates were computed by conventional nearest-integer rounding (half up), then classified with the same thresholds. Of 264 tracts with a valid denominator, **10 (3.8%) change class**. 11 tract rates are within 0.5 percentage points of a class boundary; those close cases account for class sensitivity to rounding. Exact-rate class counts:
- Below 10%: 122 tracts
- 10–<20%: 71 tracts
- 20–<30%: 45 tracts
- 30% or higher: 26 tracts

Counts after rounding first:
- Below 10%: 119 tracts
- 10–<20%: 67 tracts
- 20–<30%: 52 tracts
- 30% or higher: 26 tracts

## Data caveat
6 of 270 county tracts have no positive poverty-universe denominator and are shown as no data (hatched), rather than assigned a poverty rate. Values are estimates, not exact population counts. `map_data.csv` reports both rates/classes and a tract-level change flag so the sensitivity can be checked directly.
