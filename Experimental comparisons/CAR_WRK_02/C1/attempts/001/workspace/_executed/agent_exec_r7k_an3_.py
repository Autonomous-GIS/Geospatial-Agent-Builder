from pathlib import Path
import os
out=Path(os.environ['AGENT_WORKSPACE'])
text='''# Florida PM₂.₅ site maps — methods

## Deliverables

- `fl_pm25_2023.png` and `fl_pm25_2024.png`: comparable site-symbol maps (PNG, 2460 × 2820 px, 300 dpi).
- `mapped_sites.csv`: one record per site-year shown on either map (64 rows total: 30 for 2023 and 34 for 2024).

## Inputs and selection

Used the supplied read-only `pm25_daily.csv` and `counties.geojson`. Selected records with `state_fips = 12` (Florida) and `date_local` in calendar years 2023 or 2024. The mapped measure is `pm25_daily_mean`, in the source's `Micrograms/cubic meter (LC)` units; it is expressed on the maps as µg/m³. The included observations have sample durations of `1 HOUR`, `24 HOUR`, and `24-HR BLK AVG`.

A monitoring site is identified by state FIPS, county FIPS, and site number. Multiple POCs (parameter occurrence codes) at the same site and coordinates are combined; they are not drawn as separate markers. For every site and local calendar date, I took the arithmetic mean of all available `pm25_daily_mean` records for that site-date. The annual site mean is the arithmetic mean of those site-date means across observed dates, giving each observed date equal weight regardless of how many records were reported that day. Missing values, if present, do not contribute to a mean. No data are imputed for unobserved days.

## Comparative map design

Both maps use the same county geometry, projected CRS (EPSG:3086, NAD83 / Florida GDL Albers), extent, layout, marker size, and continuous sequential `YlOrRd` color scale. The fixed color limits are 5–10 µg/m³, with the same labeled ticks on both maps. The annual site means in these outputs range from 6.690 to 9.907 µg/m³ in 2023 and from 5.284 to 8.771 µg/m³ in 2024, so all plotted values lie within the scale. County outlines are geographic context only; points represent monitoring sites, not county averages. No interpolation or basemap was used.

`mapped_sites.csv` retains site coordinates as latitude/longitude (WGS84) and includes year, site and county identifiers/name, annual site mean, observed calendar-day count, source measurement-record count, and distinct POC count. FIPS fields are zero-padded strings.

## Interpretation and limitations

These are descriptive averages over the dates and records available at each monitoring site, not regulatory design values, a complete-day-weighted state exposure estimate, or evidence of statistically significant change. Monitoring coverage is uneven by site and differs between years (including the number of represented sites); the 2023 and 2024 site averages are therefore not a perfectly controlled panel comparison. The source also mixes sampling durations and POCs, which are combined here as supplied rather than harmonized by instrument or duration. Close-by sites may appear visually crowded at statewide scale; their separate site records remain in the CSV. Do not infer conditions between stations from the maps.
'''
(out/'map_methods.md').write_text(text,encoding='utf-8')
print('wrote',out/'map_methods.md',(out/'map_methods.md').stat().st_size)
print('deliverables',[(n,(out/n).stat().st_size) for n in ['fl_pm25_2023.png','fl_pm25_2024.png','mapped_sites.csv','map_methods.md']])