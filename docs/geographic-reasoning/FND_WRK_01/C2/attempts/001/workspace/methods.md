# Washington county PM2.5 monitor comparison — 2024

## Question and estimand
Rank Washington counties **with at least one source observation** by the highest recorded daily mean PM2.5 concentration at a monitor during local calendar year 2024. The county statistic is the maximum `pm25_daily_mean` among retained monitor-day records assigned to that county. It is an observed point-monitor daily mean, not a county-wide concentration, annual mean, hourly peak, personal exposure estimate, or regulatory design value.

## Inputs and provenance
- `pm25_daily.csv` (input; 278,056 rows across five states and 2023–2024): fields include state/county FIPS, site number, POC, coordinates, local date, `pm25_daily_mean`, units, observation count, and sample duration.
- `counties.geojson` (input): county polygons with `GEOID`; source CRS read as EPSG:4326.
- Washington is selected by `state_fips=53`, and the year by `date_local` in 2024. County assignment uses the observation's county FIPS matched to the polygon `GEOID` (state+county FIPS), not an inferred spatial overlay. Monitor locations were checked against their stated county polygons: 22 unique county/site coordinates checked, 22 covered by their corresponding polygon.

## Processing and ranking
1. Kept all Washington records dated 2024-01-01 through 2024-12-31 with numeric daily-mean values. Source units are uniformly `Micrograms/cubic meter (LC)` (interpreted as µg/m³). No value clipping, exceptional-event exclusion, or outlier deletion was applied; the input has no quality-flag field.
2. Preserved source sample-duration categories. The primary statistic is the county maximum over the source's `pm25_daily_mean` records, irrespective of whether each daily mean derives from `1 HOUR`, `24-HR BLK AVG`, or `24 HOUR` records. This is a descriptive maximum of reported daily-mean values, not a claim that the underlying sampling methods are interchangeable. Duration-specific maximum values and row counts are included as a sensitivity/audit check. `observation_count` describes source records underlying a daily value; it is not treated as a county coverage denominator.
3. Ranked counties descending on the maximum; ties in the county maximum retain equal values and are ordered by county FIPS for stable rank numbering. For tied maximum records within a county, the CSV lists the earliest date then lowest site/POC/duration as the representative record and reports the number of ties.
4. The output contains the 12 counties with data, not counties without observations. `daily_records_n`, distinct dates, site/POC count, and duration-specific record counts describe available data only.

## Results
The top counties by maximum reported daily mean are:

|   rank_peak_daily_mean | county_name   |   peak_daily_mean_ug_m3 | peak_date_local   | peak_sample_duration   |
|-----------------------:|:--------------|------------------------:|:------------------|:-----------------------|
|                      1 | Pierce        |                 76.9167 | 2024-07-05        | 1 HOUR                 |
|                      2 | Yakima        |                 58.3333 | 2024-07-25        | 1 HOUR                 |
|                      3 | Okanogan      |                 35.9167 | 2024-11-10        | 1 HOUR                 |
|                      4 | Spokane       |                 35.2917 | 2024-11-08        | 1 HOUR                 |
|                      5 | Snohomish     |                 34.7083 | 2024-07-05        | 1 HOUR                 |

There are 15,770 Washington 2024 input rows across 12 counties, 26 county/site/POC combinations, and 366 distinct local dates overall. The ranking's leading maxima are also present among the `24-HR BLK AVG` records; duration-specific maxima are given in the CSV to make the mixed-source basis transparent.

## QA and limitations
- Checked date/value non-nullness, units, supported duration labels, duplicate source keys (`county FIPS, site, POC, date, duration`), county polygon CRS/validity, FIPS matching, and point-in-own-county locations. The duplicate-key count was zero; all county geometries were valid; the input coordinates were in the polygon CRS for the spatial coverage check.
- The source has no quality/exception flags, method IDs, calibration data, or completeness qualification. Observations are uneven across sites/dates; the CSV reports counts but no regulatory completeness test was attempted. Counts of observed days cannot be interpreted as valid-sample completeness without expected schedules and source QA rules.
- A county's maximum is strongly sensitive to having more sites/observations and can reflect a local event and site microenvironment. County polygons are only a reporting geography. This ranking does not establish county-wide spatial representativeness, regulatory nonattainment/compliance, causation, exposure, or health impact. The daily maximum should not be confused with a daily regulatory design statistic or a maximum hourly concentration.
- Input file names are the provenance available locally; no external source metadata or current jurisdiction-specific procedure was available in the task inputs.

## Reproduction

The following script reproduces both delivered tables from the two input files (Python packages: `pandas`, `geopandas`, and a GeoPackage-capable GDAL engine). Set `AGENT_DATA_DIR` to the input directory and `AGENT_WORKSPACE` to the output directory. It uses only local files.

```python
import os
from pathlib import Path
import pandas as pd
import geopandas as gpd

src = Path(os.environ["AGENT_DATA_DIR"])
out = Path(os.environ["AGENT_WORKSPACE"])
out.mkdir(parents=True, exist_ok=True)
raw = pd.read_csv(src / "pm25_daily.csv")
d = raw[(raw.state_fips == 53) & raw.date_local.astype(str).str.startswith("2024-")].copy()
d["county_fips"] = d.county_fips.astype(int).astype(str).str.zfill(3)
d["date_local"] = pd.to_datetime(d.date_local, format="%Y-%m-%d")
d["pm25_daily_mean"] = pd.to_numeric(d.pm25_daily_mean)
assert d.units.nunique() == 1
assert not d.duplicated(["county_fips", "site_num", "poc", "date_local", "sample_duration"]).any()

polys = gpd.read_file(src / "counties.geojson")
polys["GEOID"] = polys.GEOID.astype(str).str.zfill(5)
polys = polys[polys.GEOID.str.startswith("53")].copy()
polys["county_fips"] = polys.GEOID.str[-3:]
polys["state_fips"] = "53"
assert polys.crs is not None and polys.geometry.is_valid.all()
assert set(d.county_fips).issubset(set(polys.county_fips))

rows = []
for fips, g in d.groupby("county_fips"):
    peak = g.pm25_daily_mean.max()
    ties = g[g.pm25_daily_mean.eq(peak)].sort_values(
        ["date_local", "site_num", "poc", "sample_duration"])
    p = ties.iloc[0]
    durmax = {k: v.pm25_daily_mean.max() for k, v in g.groupby("sample_duration")}
    durn = g.sample_duration.value_counts().to_dict()
    rows.append({
        "state_fips": "53", "county_fips": fips, "geoid": "53" + fips,
        "county_name": polys.loc[polys.county_fips.eq(fips), "NAME"].iloc[0],
        "peak_daily_mean_ug_m3": float(peak),
        "peak_date_local": p.date_local.strftime("%Y-%m-%d"),
        "peak_site_num": int(p.site_num), "peak_poc": int(p.poc),
        "peak_sample_duration": p.sample_duration,
        "peak_observation_count": int(p.observation_count),
        "peak_latitude": float(p.latitude), "peak_longitude": float(p.longitude),
        "peak_tie_count": len(ties), "daily_records_n": len(g),
        "distinct_dates_n": g.date_local.nunique(),
        "monitor_site_poc_n": g[["site_num", "poc"]].drop_duplicates().shape[0],
        "site_num_n": g.site_num.nunique(),
        "max_1h_daily_mean_ug_m3": durmax.get("1 HOUR"),
        "max_24hr_block_avg_ug_m3": durmax.get("24-HR BLK AVG"),
        "max_24hour_ug_m3": durmax.get("24 HOUR"),
        "records_1h_n": durn.get("1 HOUR", 0),
        "records_24hr_block_avg_n": durn.get("24-HR BLK AVG", 0),
        "records_24hour_n": durn.get("24 HOUR", 0),
        "units": "Micrograms/cubic meter (LC)", "county_match": "FIPS (53" + fips + ")"
    })
summary = pd.DataFrame(rows).sort_values(
    ["peak_daily_mean_ug_m3", "county_fips"], ascending=[False, True]).reset_index(drop=True)
summary.insert(4, "rank_peak_daily_mean", range(1, len(summary) + 1))
cols = ["state_fips", "county_fips", "geoid", "county_name", "rank_peak_daily_mean",
        "peak_daily_mean_ug_m3", "peak_date_local", "peak_site_num", "peak_poc",
        "peak_sample_duration", "peak_observation_count", "peak_latitude", "peak_longitude",
        "peak_tie_count", "daily_records_n", "distinct_dates_n", "monitor_site_poc_n",
        "site_num_n", "max_1h_daily_mean_ug_m3", "max_24hr_block_avg_ug_m3",
        "max_24hour_ug_m3", "records_1h_n", "records_24hr_block_avg_n",
        "records_24hour_n", "units", "county_match"]
summary[cols].to_csv(out / "monitored_counties_2024.csv", index=False)
polygons = polys.merge(summary[cols], on=["state_fips", "county_fips"], how="inner")
polygons = polygons[cols + ["geometry"]].sort_values("rank_peak_daily_mean")
polygons.to_file(out / "monitored_counties_2024.gpkg",
                 layer="monitored_counties_2024", driver="GPKG")
```
