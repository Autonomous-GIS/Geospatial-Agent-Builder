# Washington 2024 PM₂.₅ monitor map — methods

## Deliverables and interpretation
- `wa_monitor_map.png`: point map of recorded 2024 PM₂.₅ values at Washington monitoring locations.
- `mapped_site_values.csv`: one row per mapped monitoring location, with the plotted annual value and coverage/provenance fields.
- The map displays **measurements summarized at monitor locations**, not a continuous concentration surface. County boundaries are geographic context only.

## Inputs and filtering
- `pm25_daily.csv` was filtered to `state_fips = 53` (Washington) and `date_local` within calendar year 2024.
- The selected rows have units `Micrograms/cubic meter (LC)`. The displayed unit is µg/m³. The source includes `sample_duration` values of 1 HOUR, 24 HOUR, and 24-HR BLK AVG; all matching source rows were retained.
- Geographic context comes from `counties.geojson`, filtered to Washington counties. County polygons were reprojected from the file's declared CRS84 to EPSG:5070 for plotting.
- Location key: state FIPS + county FIPS + site number. POC records at the same location are combined, yielding 22 mapped locations.

## Summary calculation
1. For each location and local calendar date, take the arithmetic mean of all available `pm25_daily_mean` records for that location-date. This avoids counting dates multiple times simply because multiple POC/sample-duration rows are present.
2. For each location, take the unweighted arithmetic mean of those available site-day means. This is `mean_pm25_2024` and controls marker color.
3. CSV also reports the median/minimum/maximum of site-day means, source record count, distinct POCs, sample-duration types, first/last observed dates, and number of site-days. There is no completeness threshold; sites with short records remain shown and are explicitly characterized by their coverage.

The result is a mean of available recorded site-day values, **not** a completeness-adjusted annual mean or a population-weighted exposure estimate. Records may have differing temporal support/sample durations, and quality flags or provider-specific completeness metadata are not included in these inputs. Thus differences should be read as differences among the recorded summaries, with coverage and measurement comparability in mind. No negative input values were discarded or silently altered; annual site means shown are positive.

## Map design and limitations
- Sequential viridis color ramp encodes the site mean; marker size is constant, and markers are outlined for visibility. The map includes all 22 location summaries.
- County fills/boundaries are not values and should not be interpreted as county-level summaries.
- The map does not interpolate between monitors, imply spatial coverage away from sites, or apply a health-standard/AQI classification.
- Inputs do not provide monitor names, quality-control flags, a jurisdictional standard/version, or a validation reference. Those were not inferred.

## Reproduction
Inputs: `pm25_daily.csv`, `counties.geojson`. Select Washington state FIPS 53 and local dates in 2024; group to location-date mean, then location mean as described above. Point coordinates are taken from the records (longitude/latitude, represented as EPSG:4326 for points). Counties are displayed in EPSG:5070. Outputs use UTF-8 CSV and a 220 dpi PNG.
