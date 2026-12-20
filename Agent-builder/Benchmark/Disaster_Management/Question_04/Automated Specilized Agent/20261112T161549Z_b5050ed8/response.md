## Assessment

The draft is inconsistent with the supplied population total. The 116 unique Lancaster County tracts sum to **552,984 residents** in `P1_001N`, matching the draft’s stated study-area total. The draft exposure count is **691,230**—**138,246 more than the total**, or exactly **125%** of it. If both figures refer to residents in the same study area and population universe, the exposure count cannot be correct.

The supplied footprint intersects five tracts, whose populations sum to **22,680**. That is a coarse upper bound on residents who could be in the footprint, assuming the tract counts and boundaries represent the same population. A full-count-of-every-touched-tract method would give 22,680, not the draft value. A check that repeats tract counts for each of the **33** footprint–tract intersection pairs gives 128,284—also not 691,230.

## Alternative estimate from the supplied geography

I unioned the supplied footprint polygons, projected the footprint and tract geometries to EPSG:26918, and allocated each tract’s population in proportion to its area inside the footprint:

> **Tract population × (tract area inside footprint ÷ full tract area)**

The resulting estimate is **864.3 residents**, or **about 860**—approximately **0.16%** of the study-area total.

| Census tract | Population | Tract area inside footprint | Area-weighted residents |
|---|---:|---:|---:|
| 2 | 3,019 | 0.69% | 20.9 |
| 118.02 | 6,132 | 0.59% | 35.9 |
| 132.02 | 6,042 | 2.22% | 134.3 |
| 133.01 | 4,471 | 2.56% | 114.4 |
| 134 | 3,016 | 18.53% | 558.9 |
| **Total** |  |  | **864.3** |

This is a **screening estimate**, not a count of observed affected people. It assumes population is uniformly distributed within each tract polygon; actual residences may be clustered elsewhere. The population layer is for 2020, while the footprint filename indicates 2021. The supplied evidence does not establish the footprint’s depth, duration, or delineation method, so this estimate does not measure damage or flood impact.

## What is demonstrated—and what remains unknown

The population-total contradiction, the exact 1.25 ratio, and the intersection checks are demonstrated by the supplied files. The ratio alone does **not** prove the draft was produced by applying a 25% multiplier. A mismatched population basis, duplication, scaling, join, or transcription error are possible explanations, but the draft file does not provide its calculation method, so its actual cause cannot be determined.

The tract-level calculations are saved in `Workspace/ida_tract_area_weighted_exposure.csv`; the summary and validation checks are in `Workspace/ida_exposure_assessment_summary.json`.
