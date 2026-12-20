from pathlib import Path
import os, geopandas as gpd, pandas as pd
out=Path(os.environ['AGENT_WORKSPACE'])
md='''# Washington PM2.5 monitored-county comparison (2024)

## Result and interpretation

This comparison ranks **Washington counties with at least one usable 2024 record** by the largest value of `pm25_daily_mean` recorded at any monitor in that county. It is a maximum **daily mean** comparison—not a ranking by annual average, an hourly instantaneous peak, or an EPA regulatory design value. The supplied source labels the measure `Micrograms/cubic meter (LC)` (local conditions); values are reported in µg/m³ at local conditions and retained to six decimal places in the CSV.

The highest county maximum is **Pierce County: 76.916667 µg/m³ on 2024-07-05** (site 29, POC 5). The next two are Yakima (58.333333 on 2024-07-25) and Okanogan (35.916667 on 2024-11-10). The input has 2024 observations for 12 Washington counties; those 12 are included. Counties without a qualifying record are not assigned zero and are not included. Thus this ranks observed county maxima, not every county's underlying air quality; the county maximum can also be affected by monitor placement and sampling coverage.

## Inputs

Read-only files supplied in `AGENT_DATA_DIR`:

- `pm25_daily.csv` — daily PM2.5 records, including state/county FIPS, site number, POC, local date, daily mean, units, contributing observation count, and sample duration.
- `counties.geojson` — county polygons with `GEOID`, `STATEFP`, and `NAME`; used only for geometry and county names.

No outside data or network access was used. Washington is selected by state FIPS `53`; county joins use the five-character state+county FIPS GEOID, preserving leading zeroes.

## Procedure

1. Parse `date_local`; retain rows whose state FIPS is 53 and whose date falls in calendar year 2024. Exclude rows with missing date or `pm25_daily_mean`.
2. For each county GEOID, select the largest `pm25_daily_mean` among its remaining rows. If exact maximum values tie, select the earliest date, then the lowest `site_num`, then the lowest `poc`. Rank counties by descending maximum; county GEOID ascending is the deterministic final ordering for equal county maxima.
3. Also report the number of source daily records (`n_daily_records`), distinct sites (`n_sites`), and distinct site-number/POC monitor channels (`n_monitor_pocs`) in each county in the filtered 2024 data. At the county maximum, include its date, site, POC, source sample-duration label, and source `observation_count`.
4. Join the observed counties to the supplied county polygons and export the same ranked attributes as both a CSV table and a GeoPackage polygon layer in EPSG:4326.

`observation_count` is the source's count contributing to the selected daily record; it is not the total number of county records. `site_num` plus `poc` identifies the reported monitor channel for this summary. Counts describe records in the supplied input, not completeness or regulatory monitor certification.

## Reproduction

With pandas, GeoPandas, and Shapely installed, run the following Python from an environment where `AGENT_DATA_DIR` and `AGENT_WORKSPACE` point to the supplied input and output directories:

```python
import os
from pathlib import Path
import pandas as pd
import geopandas as gpd

src = Path(os.environ["AGENT_DATA_DIR"])
out = Path(os.environ["AGENT_WORKSPACE"])
d = pd.read_csv(src / "pm25_daily.csv", dtype={"date_local": "string"})
d["date_local"] = pd.to_datetime(d["date_local"], errors="coerce")
d = d[(d.state_fips == 53)
      & d.date_local.ge("2024-01-01")
      & d.date_local.lt("2025-01-01")].dropna(
          subset=["date_local", "pm25_daily_mean"]).copy()
d["county_geoid"] = (d.state_fips.astype(int).astype(str).str.zfill(2)
                      + d.county_fips.astype(int).astype(str).str.zfill(3))

# Select the max row; resolve within-county ties deterministically.
d = d.sort_values(["county_geoid", "pm25_daily_mean", "date_local",
                   "site_num", "poc"],
                  ascending=[True, False, True, True, True])
maxrow = d.drop_duplicates("county_geoid", keep="first").copy()
counts = d.groupby("county_geoid").agg(
    n_daily_records=("pm25_daily_mean", "size"),
    n_sites=("site_num", "nunique"))
channels = (d[["county_geoid", "site_num", "poc"]].drop_duplicates()
              .groupby("county_geoid").size().rename("n_monitor_pocs"))
counts = counts.join(channels)
r = maxrow.merge(counts, on="county_geoid")
r = r.sort_values(["pm25_daily_mean", "county_geoid"],
                  ascending=[False, True]).reset_index(drop=True)
r.insert(0, "rank", range(1, len(r) + 1))
r = r.rename(columns={"pm25_daily_mean": "max_daily_mean_ug_m3_lc"})
r["date_local"] = r.date_local.dt.strftime("%Y-%m-%d")
r["state"] = "Washington"
r["state_fips"] = "53"
r["county_fips"] = r.county_geoid.str[-3:]

b = gpd.read_file(src / "counties.geojson")
b = b[(b.STATEFP.astype(str) == "53")
      & b.GEOID.astype(str).isin(r.county_geoid)].copy()
b["county_geoid"] = b.GEOID.astype(str)
b = b[["county_geoid", "NAME", "geometry"]].rename(columns={"NAME": "county"})
cols = ["rank", "state", "state_fips", "county", "county_fips",
        "county_geoid", "max_daily_mean_ug_m3_lc", "date_local", "site_num",
        "poc", "sample_duration", "observation_count", "n_daily_records",
        "n_sites", "n_monitor_pocs"]
r = r.merge(b[["county_geoid", "county"]], on="county_geoid",
            validate="one_to_one")
r[cols].to_csv(out / "monitored_counties_2024.csv", index=False,
               float_format="%.6f")
g = b.merge(r[cols], on=["county_geoid", "county"], validate="one_to_one")
g = gpd.GeoDataFrame(g, geometry="geometry", crs=b.crs).to_crs("EPSG:4326")
g.to_file(out / "monitored_counties_2024.gpkg",
           layer="monitored_counties_2024", driver="GPKG", index=False)
```

## Output schema

Both outputs have one row/feature per observed county, in rank order. `max_daily_mean_ug_m3_lc` is the selected county maximum. `date_local`, `site_num`, `poc`, `sample_duration`, and `observation_count` describe that max row. `n_daily_records`, `n_sites`, and `n_monitor_pocs` summarize the county's filtered records. The GeoPackage layer is `monitored_counties_2024`, with county polygons in EPSG:4326.
'''
(out/'methods.md').write_text(md)
# Read-back validation
csv=pd.read_csv(out/'monitored_counties_2024.csv')
g=gpd.read_file(out/'monitored_counties_2024.gpkg',layer='monitored_counties_2024')
print('CSV rows',len(csv),'GPKG rows',len(g),'CRS',g.crs,'geometry',g.geometry.geom_type.value_counts().to_dict())
print('same GEOIDs/order',csv.county_geoid.tolist()==g.county_geoid.tolist())
print('missing geometry',g.geometry.isna().sum(),'invalid',(~g.geometry.is_valid).sum())
print('top',csv.iloc[0][['county','max_daily_mean_ug_m3_lc','date_local']].to_dict())
print('created',[(x.name,x.stat().st_size) for x in out.glob('monitored_counties_2024.*')]+[(out/'methods.md').name,(out/'methods.md').stat().st_size])