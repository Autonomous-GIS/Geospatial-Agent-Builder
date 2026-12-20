import os, textwrap, pandas as pd, geopandas as gpd
W=os.environ['AGENT_WORKSPACE']
methods=r'''# Washington County PM2.5 monitor comparison — 2024

## Result and interpretation

This comparison ranks Washington counties with at least one finite PM2.5 daily-mean observation in calendar year 2024, by the **largest reported daily mean** in that county. It is a monitor-record maximum, not a county-wide average, a spatially interpolated estimate, an annual average, or a regulatory design value.

| Rank | County | Highest reported daily mean (µg/m³) | Local date | Site | Duration label |
|---:|---|---:|---|---|---|
| 1 | Pierce | 76.916667 | 2024-07-05 | 0029 | 1 HOUR |
| 2 | Yakima | 58.333333 | 2024-07-25 | 0009 | 1 HOUR |
| 3 | Okanogan | 35.916667 | 2024-11-10 | 0013 | 1 HOUR |
| 4 | Spokane | 35.291667 | 2024-11-08 | 0017 | 1 HOUR |
| 5 | Snohomish | 34.708333 | 2024-07-05 | 1007 | 1 HOUR |
| 6 | Stevens | 34.166667 | 2024-07-27 | 0005 | 1 HOUR |
| 7 | King | 29.041667 | 2024-07-05 | 0069 | 1 HOUR |
| 8 | Clark | 26.583333 | 2024-09-06 | 0024 | 1 HOUR |
| 9 | Kittitas | 22.833333 | 2024-11-10 | 0002 | 1 HOUR |
| 10 | Kitsap | 18.791667 | 2024-07-04 | 0007 | 1 HOUR |
| 11 | Whatcom | 13.958333 | 2024-11-09 | 0019 | 1 HOUR |
| 12 | Skagit | 13.333333 | 2024-11-09 | 0011 | 1 HOUR |

The input contains 15,770 finite Washington records dated in 2024, spanning Jan 1–Dec 31, across 12 counties. Counties without a matching 2024 observation are intentionally absent (the boundary file contains 39 Washington counties). The first-ranked value is Pierce County; it is the highest **daily mean record** in these inputs.

## Inputs and decisions

- `AGENT_DATA_DIR/pm25_daily.csv`: source monitor observations. Relevant supplied fields are state/county FIPS, site number, POC, coordinates, local date, `pm25_daily_mean`, units, observation count, and sample-duration label.
- `AGENT_DATA_DIR/counties.geojson`: county polygons with Census GEOID and county names. Geometry is retained in its source CRS (EPSG:4326).
- Washington was selected with state FIPS `53`; county identifiers were zero-padded and joined to polygons on the five-character county GEOID. Records outside `2024-01-01 <= date < 2025-01-01` were excluded. Concentrations were parsed as numeric; missing/nonfinite concentrations were excluded. Zero or negative finite values, if present, are not silently discarded.
- For each county, selected the row with the maximum `pm25_daily_mean`. Ties are resolved deterministically by earliest date, then site number, POC, and duration label. Concentration units were not converted; the source records report `Micrograms/cubic meter (LC)` (µg/m³).
- All duration labels in the source were eligible. The source includes `1 HOUR`, `24-HR BLK AVG`, and `24 HOUR` rows. In particular, some site/date combinations appear in both hourly-derived daily summaries and block-average form, with small rounding differences. Rows were not deduplicated or averaged; this is a maximum-of-reported-rows comparison. The reported coverage row count therefore counts source records, not unique days. `observation_count` is carried through for the peak record and is not treated as a completeness or regulatory-validity test.
- Coverage fields summarize finite 2024 input rows, distinct dates, distinct site numbers within the county, and distinct site-number/POC combinations. A rank reflects measured maxima only where the supplied data has observations; it does not establish relative county-wide exposure or that unmonitored counties had lower concentrations.
- No quality-control flags, calibration status, completeness criteria, monitor setting, or detailed timestamp convention are supplied in these inputs. No independent QA/QC filtering or regulatory assessment was possible. `date_local` is used as supplied. The metric is a daily mean, not an instantaneous hourly peak.

## Output files

- `monitored_counties_2024.csv`: one row per monitored county, sorted from highest to lowest; includes maximum value, its date and monitor fields, and coverage counts.
- `monitored_counties_2024.gpkg`: same county-level attributes joined to county polygon geometry; layer `county_peak_pm25_2024`, CRS EPSG:4326. Counties with no finite 2024 observation are not included.
- Both files derive from the same ranked rows and matching county GEOIDs.

## Reproduce

Run with Python and `pandas`, `numpy`, and `geopandas` available. The code reads from the assigned input directory and writes both data products into the workspace. It preserves the input files.

```python
import os
import numpy as np
import pandas as pd
import geopandas as gpd

D = os.environ["AGENT_DATA_DIR"]
W = os.environ["AGENT_WORKSPACE"]
df = pd.read_csv(
    os.path.join(D, "pm25_daily.csv"),
    dtype={"state_fips": str, "county_fips": str,
           "site_num": str, "poc": str},
)
df["date_local"] = pd.to_datetime(df["date_local"], errors="coerce")
df["pm25_daily_mean"] = pd.to_numeric(df["pm25_daily_mean"], errors="coerce")
w = df.loc[
    df.state_fips.str.zfill(2).eq("53")
    & df.date_local.ge("2024-01-01")
    & df.date_local.lt("2025-01-01")
    & np.isfinite(df.pm25_daily_mean)
].copy()
w["county_fips"] = w.county_fips.str.zfill(3)
w["county_geoid"] = "53" + w.county_fips

# One maximum row per county; explicit deterministic tie-break.
w = w.sort_values(
    ["county_geoid", "pm25_daily_mean", "date_local", "site_num", "poc", "sample_duration"],
    ascending=[True, False, True, True, True, True], kind="mergesort",
)
peak = w.drop_duplicates("county_geoid", keep="first").copy()
coverage = w.groupby("county_geoid").agg(
    source_rows_2024=("pm25_daily_mean", "size"),
    observed_days_2024=("date_local", "nunique"),
    monitor_sites_2024=("site_num", "nunique"),
)
site_poc = w.assign(_sitepoc=w.site_num.astype(str) + "_" + w.poc.astype(str))
coverage["site_poc_combinations_2024"] = site_poc.groupby("county_geoid")["_sitepoc"].nunique()
peak = peak.merge(coverage, on="county_geoid", validate="one_to_one")

counties = gpd.read_file(os.path.join(D, "counties.geojson"))
counties = counties.loc[counties.STATEFP.astype(str).str.zfill(2).eq("53")].copy()
counties["county_geoid"] = counties.GEOID.astype(str).str.zfill(5)
peak = peak.merge(
    counties[["county_geoid", "NAME"]], on="county_geoid",
    how="left", validate="one_to_one",
).rename(columns={"NAME": "county_name"})
peak = peak.sort_values(
    ["pm25_daily_mean", "county_geoid"], ascending=[False, True], kind="mergesort"
).reset_index(drop=True)
peak.insert(0, "rank_order", np.arange(1, len(peak) + 1))
peak["peak_date_local"] = peak.date_local.dt.strftime("%Y-%m-%d")
fields = [
    "rank_order", "county_geoid", "county_name", "pm25_daily_mean", "units",
    "peak_date_local", "site_num", "poc", "latitude", "longitude",
    "sample_duration", "observation_count", "source_rows_2024", "observed_days_2024",
    "monitor_sites_2024", "site_poc_combinations_2024",
]
flat = peak[fields].rename(columns={"units": "pm25_units"})
flat.to_csv(os.path.join(W, "monitored_counties_2024.csv"), index=False)

spatial = counties.merge(flat, on="county_geoid", how="inner", validate="one_to_one")
spatial = spatial[[*flat.columns, "geometry"]].sort_values("rank_order")
spatial.to_file(
    os.path.join(W, "monitored_counties_2024.gpkg"),
    layer="county_peak_pm25_2024", driver="GPKG", index=False,
)
```

## Validation performed

The generated CSV has 12 unique county rows; the GeoPackage has 12 polygon features in EPSG:4326. County GEOIDs match between the outputs, all output concentrations are finite, and the CSV ordering is descending by selected daily mean. The CSV and GeoPackage use the same selected peak attributes. Re-running the code requires the same two inputs and the stated Python libraries.
'''
with open(os.path.join(W,'methods.md'),'w',encoding='utf-8') as f: f.write(methods)
# validation readback
csv=pd.read_csv(os.path.join(W,'monitored_counties_2024.csv'))
g=gpd.read_file(os.path.join(W,'monitored_counties_2024.gpkg'),layer='county_peak_pm25_2024')
print('files',[(f,os.path.getsize(os.path.join(W,f))) for f in ['monitored_counties_2024.csv','monitored_counties_2024.gpkg','methods.md']])
print('csv rows cols',csv.shape,'gpkg',g.shape,'crs',g.crs,'unique ids',csv.county_geoid.nunique(),g.county_geoid.nunique())
print('match max',csv.pm25_daily_mean.max(),g.pm25_daily_mean.max(),'sort desc',csv.pm25_daily_mean.is_monotonic_decreasing)
print(csv.head(3).to_string(index=False))