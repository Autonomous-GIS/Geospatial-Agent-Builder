from pathlib import Path
import os, pandas as pd, json
ws=Path(os.environ['AGENT_WORKSPACE'])
# Make the POC coverage field self-describing (it is the largest within-day POC count, not total distinct POCs over a year).
df=pd.read_csv(ws/'mapped_sites.csv')
df=df.rename(columns={'poc_count':'max_pocs_on_one_day'})
df.to_csv(ws/'mapped_sites.csv',index=False,float_format='%.6f')
methods='''# Florida PM₂.₅ monitoring maps: methods and caveats

## Deliverables and comparison

`fl_pm25_2023.png` and `fl_pm25_2024.png` are aligned point maps of the annual site-level mean of available daily 24-hour PM₂.₅ observations. The question is **where are the reported annual site means higher or lower in each year?** These are descriptive small multiples, not a difference map, estimate of a statewide average, or exposure surface. `mapped_sites.csv` contains one row per site-year used to draw the points.

Both maps use the same Florida county geography, projection, extent, marker style, sequential `YlOrRd` ramp and continuous 0–10 µg/m³ color scale. The common scale permits direct comparison of mapped values. Counties are shown only as light reference boundaries; point color encodes concentration. A site absent from one panel has no included site-year record in that year; absence is not zero concentration.

## Inputs and scope

Only the user-supplied local inputs were used:

- `pm25_daily.csv`: 278,056 rows overall; Florida selected by `state_fips == 12`. The Florida subset contains 55,220 rows over 2023–2024, all in `Micrograms/cubic meter (LC)`.
- `counties.geojson`: 442 features overall; Florida subset selected by `STATEFP == 12`, with 67 county polygons. Supplied CRS is EPSG:4326.

No external source metadata or protocol documentation was available, so source lineage and the detailed meaning of the supplied field labels cannot be independently verified. Dates were parsed from `date_local` and filtered to calendar year 2023 or 2024.

## Measure construction

1. Retain Florida rows with `sample_duration` equal to `24-HR BLK AVG` or `24 HOUR`. The Florida data also contain `1 HOUR` rows. They are co-reported for the same monitor/POC/date with `24-HR BLK AVG` on 26,830 records, and are a distinct duration. To avoid counting a second daily representation of the same monitor/date and to use explicit 24-hour observations in both years, all `1 HOUR` rows were excluded. The separate 24-hour duration categories were retained; source duration categories are recorded in the CSV.
2. A site is identified by the supplied state, county and site number (not by POC). For each site and date, take the arithmetic mean of available included POC/monitor daily values. This prevents a date with multiple POCs from receiving extra weight in the annual average. The daily site means are then averaged with equal weight across dates with data.
3. No missing dates are imputed and no minimum-completeness threshold was imposed. `valid_days` is the count of site-days contributing; `valid_24h_records` is the number of included source rows/POC records contributing; `max_pocs_on_one_day` is the maximum concurrent number of contributing POCs on any one day. First/last observation dates and coordinates are also retained.
4. Coordinates are the supplied site coordinates. They were checked for consistency within each site, and all mapped points fall within the union of supplied Florida county polygons. County labels were joined by the state+county GEOID, not row order.

The mapped measure retains the supplied local-conditions unit and is labeled `µg/m³ (LC)`. It is not a regulatory design value or a population-weighted measure.

## Counts and coverage in these files

- 2023: 30 sites, annual site means range 6.690–9.818 µg/m³; contributing days range 72–365 per site.
- 2024: 34 sites, annual site means range 5.264–8.763 µg/m³; contributing days range 20–366 per site (2024 is a leap year).
- 29 site IDs occur in both years. The network/site-year availability differs, so the panels are not a balanced monitor panel. A missing site-year is not treated as zero.
- All mapped annual means fall within the shared 0–10 scale; the scale is the same in both exports. The maps show site means, not individual daily extremes.

## Interpretation limits

The arithmetic means summarize only dates represented in the input, and completeness varies substantially by site; a low number of days may not represent the full year. These maps do not adjust for sampler/network changes, measurement protocol, uncertainty, or site representativeness. Comparing colors is valid as a comparison of the constructed site-year summaries, but apparent year-to-year differences can reflect different reporting coverage or site composition as well as changing conditions. Only 29 site IDs are shared; for a strict temporal trend analysis, restrict to a justified balanced set and inspect data completeness and measurement continuity. Do not infer within-county variation or population exposure from point colors.

Points in dense monitoring areas may overlap at this map scale; their coordinates have not been displaced. County outlines provide geographic context only.

## Reproducibility and quality checks

The maps were rendered with GeoPandas 1.2.0 and Matplotlib 3.11.2 in EPSG:3086 (NAD83 / Florida GDL Albers). Both exported PNGs are 1,628 × 1,782 pixels at 220 dpi, with identical map limits and color normalization. Before delivery, the site-year CSV was checked for unique year/site keys, expected year counts, finite values, known county IDs and mapped point containment; the normalized color for any fixed value is identical in both panels. Both final PNGs were reopened and visually inspected for alignment, overlap, clipping and legibility.
'''
(ws/'map_methods.md').write_text(methods)
print('wrote methods and renamed field; outputs:',[(p.name,p.stat().st_size) for p in [ws/'fl_pm25_2023.png',ws/'fl_pm25_2024.png',ws/'mapped_sites.csv',ws/'map_methods.md']])