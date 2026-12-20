# Washington 2024 PM2.5 monitor map — methods

## Deliverables and interpretation
- `wa_monitor_map.png`: point map of Washington monitoring sites; color is the station-level mean described below.
- `mapped_site_values.csv`: one row per physical monitoring site, with coordinates, site value, POC counts, retained record counts and date coverage.
- This is a descriptive map of recorded outdoor monitoring observations at discrete locations. It is **not** an interpolated concentration surface, personal exposure map, AQI, regulatory comparison, or health-risk assessment.

## Inputs and provenance
- Read-only input: `pm25_daily.csv` (278,056 rows; source provider/version not supplied) and `counties.geojson` (442 features; CRS recorded as EPSG:4326; Washington subset has 39 counties).
- The data table spans 2023-01-01 through 2024-12-31. Selected `state_fips = 53` (Washington) and date-local calendar year 2024.
- Fields used: `county_fips`, `site_num`, `poc`, `latitude`, `longitude`, `date_local`, `pm25_daily_mean`, `units`, `sample_duration`. Units were consistently `Micrograms/cubic meter (LC)` for the retained records. Values are reported here as µg/m³ (LC); no unit conversion was performed.
- Source date/time semantics, timezone, method, QA/qualifier flags and source version are not provided in the input. `date_local` was filtered as its literal calendar date; no timezone conversion was attempted.

## Selection and calculation
- Selected records with `sample_duration = 24-HR BLK AVG` only: 7,711 observations, 23 site-POC channels, at 22 physical sites, in 366 unique dates statewide.
- The file contains other durations for Washington in 2024: 7,831 `1 HOUR` records and 228 `24 HOUR` records. They were excluded, not silently combined: their duration labels differ from the selected, dominant `24-HR BLK AVG` product and no source code dictionary was supplied to establish equivalence. In particular, 1-hour records are not substituted for 24-hour records.
- Observation key checked for duplicates after selection: state + county + site + POC + date + duration; retained duplicate count = 0. Missing values among retained required fields = 0. No rows were removed for value magnitude; negative values, if present, were retained as recorded.
- For each POC at a physical location, calculated the arithmetic mean of its recorded 2024 `pm25_daily_mean` values. Where multiple POCs exist at one site, the mapped site value is the **unweighted mean of those POC-specific means**. This gives each channel equal weight rather than letting a channel with more records dominate. The 22 physical sites summarize 23 site-POC channels and 7,711 records.
- No minimum completeness threshold was used to discard a site. The CSV reports unique recorded dates and coverage relative to 366 calendar days. Marker shape distinguishes sites with <75% of dates from the rest; this is a descriptive flag, not a regulatory completeness test.

## Spatial representation and styling
- Input county polygons are in EPSG:4326. The CSV has no coordinate CRS metadata. Based on the latitude/longitude field names and placement against the supplied county polygons, coordinates were interpreted as longitude/latitude degrees and provisionally assigned EPSG:4326 for point construction, then transformed to EPSG:3857 (Web Mercator, display only; no distances or areas were measured). County polygons were reprojected from EPSG:4326 to EPSG:3857. The overlay is a plausibility check, not proof of the source datum.
- Counties are shown only as geographic context. Points remain discrete; no interpolation, buffers or areal aggregation was performed. Unsampled areas are unknown from this map.
- Continuous sequential cividis encoding with a fixed displayed range of 3.5–8.5 µg/m³; site values are not classified as health or regulatory categories. The observed station-summary range is 3.93–8.31 µg/m³. No AQI conversion or threshold interpretation was applied.

## Limitations and validation
- The selected value is a simple average of available daily means within POC, then an equal-channel site mean; it is not asserted to be an official annual design value. Record coverage varies. Lowest site date coverage is 73 of 366 days; sites below 75% are Okanogan (73 days), Snohomish (197 days).
- No quality flags, completeness/exceptional-event criteria, method metadata, monitor siting class, meteorology, or source documentation were supplied. Thus no regulatory validity, causal mechanism, population exposure or health conclusion is supported.
- Geospatial checks: retained coordinates are valid degree ranges; coordinates are stable within channels and sites; all 22 mapped points fall within the supplied Washington county geometries after reprojection. Counties were verified as 39 WA features; map uses their boundary context.
- Interpretation: colors describe averages at monitor locations only. Differences may reflect local siting, sampling/coverage, and atmospheric variability; this map alone cannot distinguish those causes.
