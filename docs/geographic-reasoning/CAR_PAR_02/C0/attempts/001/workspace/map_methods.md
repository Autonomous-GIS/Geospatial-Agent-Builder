# Map methods: Washington 2024 PM₂.₅ monitoring values

## Inputs and scope
- `pm25_daily.csv`: supplied daily monitoring records. Filtered to `state_fips = 53` and `date_local` in calendar year 2024; records without a numeric daily mean or usable site coordinates/identifiers were excluded.
- `counties.geojson`: supplied county polygons. Used for Washington county outlines and county names; filtered on `STATEFP = 53`.
- The source unit is `Micrograms/cubic meter (LC)`, reported here as μg/m³. All available `sample_duration` categories in the filtered records were retained (1 HOUR, 24-HR BLK AVG, 24 HOUR).

## Site value calculation
A mapped site is a unique state/county/site number and coordinate combination. Where multiple parameter-occurrence codes (POCs) report for the same site on the same local date, their recorded `pm25_daily_mean` values are averaged to one site-day value. The annual site statistic is the arithmetic mean of these observed site-day values over 2024. Each observed date has equal weight; missing dates are not imputed. Reported values, including any negative daily values, were not clipped or otherwise adjusted. This yields 22 mapped sites.

`mapped_site_values.csv` contains one row per site. `annual_mean_pm25` is rounded to three decimals; `observed_days` counts dates represented after within-day POC averaging; `record_count` counts source rows used; `poc_values` and `duration_types` summarize source channels/durations. First/last observed dates describe the available 2024 record window, not necessarily continuous coverage. County/site codes and coordinates are retained for linkage and mapping; county FIPS are zero-padded to three characters in the CSV.

## Map design
- Point color encodes annual mean using a continuous viridis scale from 3.5 to 8.5 μg/m³ (values outside the range would be color-clipped; the 22 site means fall within it). The statewide map labels sites to one decimal; a Puget Sound detail panel makes the dense west-side cluster easier to distinguish.
- County outlines are context only; values are located at monitoring points. There is **no interpolation** and no county-level estimate or population weighting.
- Geometries and point coordinates were transformed from longitude/latitude to **NAD83 / Conus Albers (EPSG:5070)** for display. County boundaries are from the supplied GeoJSON.

## Interpretation caveat
These are descriptive averages of available recorded site-day measurements, not a complete spatial surface or a regulatory attainment determination. Temporal coverage varies: most sites have roughly 350–366 observed days, while some have substantially fewer (for example, one site has 77). Sites with different coverage may not represent identical temporal samples; consult `observed_days` and `record_count` when comparing locations.
