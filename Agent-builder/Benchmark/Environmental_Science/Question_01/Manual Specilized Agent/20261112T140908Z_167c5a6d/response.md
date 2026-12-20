## Defensible analysis

The strongest analysis supported by the supplied data is a **descriptive map and comparison of the 2024 PM2.5 values at the monitoring sites**—not a map of measured air quality everywhere in the three states. The monitor layer has 87 point records with a `pm25_ug_m3` field; the screening-location layer has 163 points but **no PM2.5 measurements**. Its locations can be targets for a future estimate, not observations.

For a regional screening estimate, interpolation could be considered only after checking the annual statistic, monitor eligibility and completeness, and spatial distribution, then comparing candidate methods using **spatially blocked validation** and reporting prediction error and uncertainty. Predictions should be limited to areas with monitor support, with distance-to-monitor or equivalent coverage information shown. Spatial cross-validation is not a substitute for a separate independent validation sample.

## Coverage and data limitations

- The 87 monitor points are in EPSG:4326 and span approximately **−80.485 to −73.755 longitude, 39.363 to 44.393 latitude**. The 163 screening points span **−80.134 to −74.138 longitude, 39.702 to 44.039 latitude**. These extents describe bounds; they do not show that sites are evenly distributed or that every part of Pennsylvania, New Jersey, and New York is well represented.
- The screening points have no measured values, and no state or study-area boundary layer was supplied. I therefore cannot verify coverage by state, county, or population, or quantify gaps between sites.
- The candidate EPA table has 1,335 rows and includes fields for year, units, completeness, and related statistics, but it is not the same thing as 1,335 independent monitoring locations. The table has missing values in some fields, including 720 missing method names and 95 missing pollutant standards. Those fields and the actual annual-statistic definition should be checked before selecting or interpreting records.
- The inspected monitor and screening layers have valid point geometries, but their source URL, custodian, license, and accuracy metadata are absent. The supplied data do not establish the provenance or rights needed for consequential use.
- The supplied data cover **2024 only**; they do not support conclusions about daily episodes, long-term trends, personal exposure, or causal effects.

## What was—and was not—computed

I inspected and validated the monitor and screening point layers. **No interpolation, site-to-screen prediction, spatial coverage statistic, or accuracy assessment was computed.** The available tools do not provide a point-interpolation operator, and there is no supplied prediction surface to sample at the screening points. Consequently, there are no defensible predicted values or prediction errors to report.

Inputs inspected:

- `source_002` — `pm25_2024_eligible_monitors.gpkg` (87 points; `pm25_ug_m3`)
- `source_003` — `pm25_screen_grid.gpkg` (163 points; locations only)
- `source_001` — `epa_pm25_2024_panjny_candidate_rows.csv` (1,335 table rows)

No derived artifact was produced. Any eventual continuous surface should be labeled **screening-level**, accompanied by independent validation and uncertainty/coverage diagnostics, and reviewed by a qualified air-quality scientist before consequential use.
