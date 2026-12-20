## Defensible analysis

The strongest analysis supported by the supplied files is a **description of the monitor-site values and their spatial coverage of the screening locations**. The 87 monitor points are observations; the 163 screening locations are points without PM2.5 values. Any values assigned to those locations would therefore be **predictions**, not measurements.

A useful first product is a map of the monitor values and screening locations, paired with nearest-monitor distance for each screening point. From the supplied coordinates, the approximate great-circle nearest-monitor distance has a **38.1 km median** and ranges from **3.7 to 112.7 km**. **58 of 163** screening locations are more than 50 km from a monitor, and **22** are more than 75 km away. These distances describe proximity, not whether a monitor represents the air quality at a screening location.

The monitor counts are **47 in Pennsylvania, 22 in New York and 18 in New Jersey**. As a strictly descriptive summary of the supplied site values, the unweighted site means are 7.18 µg/m³ in PA, 6.34 in NY and 6.33 in NJ. They are **not statewide concentrations**: they do not account for area, population or uneven monitor placement.

## Interpolation: conditional, screening-only

The supplied methods table describes IDW surfaces using power 2 and 4 or 8 neighbors, with 69 training and 18 withheld sites. Those could be tested as **exploratory screening interpolations**, but the supplied files contain the method metadata—not the raster surfaces or enough information to verify the withholding design or the surfaces’ accuracy.

Before interpolating or comparing site values, confirm that the single `pm25_ug_m3` value per monitor represents a comparable statistic. The candidate EPA records contain repeated entries by site and include 1-hour, 24-hour and 24-hour block-average records. Exact-value matches to the 87-site layer span all three durations. The supplied site layer does not identify the precise source record or selection rule. Harmonize the statistic, sampling support, monitor/POC selection and completeness criteria first; do not label a result an annual mean or regulatory design value without confirming its definition.

If proceeding, compare IDW-4 and IDW-8 and validate with spatially separated holdouts suited to the intended regional prediction. Report error and bias alongside distance from monitors. Limit or flag predictions where validation indicates poor support; the monitor convex hull alone is not an adequate coverage test.

## Coverage limitations

- The screening locations have no PM2.5 attribute, and their point geometries do not establish equal-area cells or an areal average.
- The network is unevenly distributed. Although 162 of 163 screening points fall inside the monitors’ geographic convex hull, that hull bridges large gaps; containment is not evidence of adequate coverage.
- The supplied inputs do not include state boundaries or state assignments for screening points, so state-specific screening-location coverage cannot be determined from these files alone.
- The data support description of the supplied 2024 site values, subject to confirming their metric. They do not, by themselves, support conclusions about daily episodes, personal exposure, regulatory compliance or a continuous measured field.

I saved the per-location nearest-monitor distances in `Workspace/pm25_screen_location_nearest_monitor.csv` and the analysis record in `Workspace/skill_task_state.json`.
