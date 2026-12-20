#!/usr/bin/env python3
"""Reproducible descriptive comparison of 2024 PM2.5 observations in two FL counties."""
import os
import json
from pathlib import Path
from shapely.geometry import shape, Point
import numpy as np
import pandas as pd

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)
INFILE = DATA / "pm25_daily.csv"
COUNTIES = {11: "Broward", 86: "Miami-Dade"}  # Florida county FIPS
YEARS = 2024

raw = pd.read_csv(INFILE)
raw["date_local"] = pd.to_datetime(raw["date_local"], errors="coerce")
d = raw[(raw.state_fips == 12) & raw.county_fips.isin(COUNTIES)
        & (raw.date_local.dt.year == YEARS)].copy()
if d.empty:
    raise ValueError("No 2024 observations for Florida counties 011 and 086")
# County names are used below only in human-readable output; FIPS are authoritative.
mi, br = 86, 11
rows = []
def add(analysis, metric, unit, mi_value=np.nan, br_value=np.nan,
        diff=np.nan, n_mi=np.nan, n_br=np.nan, detail=""):
    rows.append(dict(analysis=analysis, metric=metric, unit=unit,
                     miami_dade=mi_value, broward=br_value,
                     broward_minus_miami_dade=diff,
                     n_miami_dade=n_mi, n_broward=n_br, detail=detail))

# County polygons are used to verify that site coordinates fall in the reported county.
geo_path = DATA / "counties.geojson"
features = json.loads(geo_path.read_text())["features"]
polygons = {int(f["properties"]["COUNTYFP"]): shape(f["geometry"])
            for f in features if f["properties"]["GEOID"] in ("12011", "12086")}
# Inventory of unique monitor locations and daily records, not county population coverage.
all_sites = d.drop_duplicates(["county_fips", "site_num"])
add("coverage", "unique_site_locations_any_duration", "sites",
    int(all_sites.county_fips.eq(mi).sum()), int(all_sites.county_fips.eq(br).sum()),
    detail="Unique site_num locations with any 2024 record; sparse point monitors.")
add("coverage", "calendar_days_with_any_record", "days",
    int(d.loc[d.county_fips==mi, "date_local"].nunique()),
    int(d.loc[d.county_fips==br, "date_local"].nunique()),
    detail="2024 has 366 days; at least one record on each day does not imply county coverage.")

# Primary series: 24-hour block-average records (one record per site/date); avoids
# combining parallel duration/reporting records as though independent.
prim = d[d.sample_duration == "24-HR BLK AVG"].copy()
key = ["county_fips", "site_num", "date_local"]
if prim.duplicated(key).any():
    raise ValueError("Primary series has duplicate site/date records; inspect before summarizing")
site = (prim.groupby(["county_fips", "site_num"], as_index=False)
        .agg(site_mean=("pm25_daily_mean", "mean"), site_days=("date_local", "nunique"),
             latitude=("latitude", "first"), longitude=("longitude", "first")))
county_site = site.groupby("county_fips").site_mean.mean()
mi_avg, br_avg = county_site[mi], county_site[br]
add("coverage", "primary_24hr_block_average_site_locations", "sites",
    int((site.county_fips==mi).sum()), int((site.county_fips==br).sum()),
    detail="Distinct sites contributing 24-HR BLK AVG primary series; two vs five is sparse spatial support.")
# One daily value per site; county daily composites equally weight monitors observed that day.
daily = prim.pivot_table(index="date_local", columns=["county_fips", "site_num"],
                         values="pm25_daily_mean")
daily_county = pd.DataFrame({c: daily[c].mean(axis=1) for c in (mi, br)})
paired = daily_county.dropna()
delta = paired[br] - paired[mi]
add("primary_24hr_block_average", "site_balanced_annual_mean", "ug/m3",
    mi_avg, br_avg, br_avg-mi_avg, int(site[site.county_fips==mi].shape[0]),
    int(site[site.county_fips==br].shape[0]),
    "Mean of each site's 2024 mean; equal weight per monitor, not county area/population.")
add("primary_24hr_block_average", "pooled_site_day_mean", "ug/m3",
    prim.loc[prim.county_fips==mi,"pm25_daily_mean"].mean(),
    prim.loc[prim.county_fips==br,"pm25_daily_mean"].mean(),
    prim.loc[prim.county_fips==br,"pm25_daily_mean"].mean()-prim.loc[prim.county_fips==mi,"pm25_daily_mean"].mean(),
    int((prim.county_fips==mi).sum()), int((prim.county_fips==br).sum()),
    "Each observed site-day weighted equally; coverage differences affect weights.")
add("primary_24hr_block_average", "paired_daily_county_composite_difference_mean", "ug/m3",
    n_mi=int(len(paired)), n_br=int(len(paired)), diff=delta.mean(),
    detail="Broward minus Miami-Dade; each date's available sites equally weighted within county; all shared observed dates.")
add("primary_24hr_block_average", "paired_daily_difference_median", "ug/m3",
    n_mi=int(len(paired)), n_br=int(len(paired)), diff=delta.median(),
    detail="Paired daily composite difference (Broward minus Miami-Dade).")
add("primary_24hr_block_average", "paired_daily_difference_positive_fraction", "fraction",
    n_mi=int(len(paired)), n_br=int(len(paired)), diff=(delta>0).mean(),
    detail="Fraction of shared dates with higher Broward composite; descriptive, not an independent-day test.")
add("primary_24hr_block_average", "paired_daily_difference_q25", "ug/m3", diff=delta.quantile(.25), detail="Broward minus Miami-Dade daily composite.")
add("primary_24hr_block_average", "paired_daily_difference_q75", "ug/m3", diff=delta.quantile(.75), detail="Broward minus Miami-Dade daily composite.")

# Site detail, including monitoring completeness and locations.
for _, s in site.iterrows():
    c = int(s.county_fips); c_name = COUNTIES[c]
    lat, lon = s.latitude, s.longitude
    add("site_detail", f"site_{int(s.site_num)}_annual_mean", "ug/m3",
        mi_value=s.site_mean if c == mi else np.nan,
        br_value=s.site_mean if c == br else np.nan,
        n_mi=int(s.site_days) if c == mi else np.nan,
        n_br=int(s.site_days) if c == br else np.nan,
        detail=f"{c_name}; site_num={int(s.site_num)}; {int(s.site_days)} of 366 days; lat={lat:.6f}, lon={lon:.6f}; within reported county polygon={polygons[c].covers(Point(lon,lat))} (site days; not area weighted).")

# Influence check: recompute equal-site annual means after omitting each site in turn.
for c in (mi, br):
    ss = site[site.county_fips == c]
    other = br if c == mi else mi
    for site_id in ss.site_num:
        own_loo = ss.loc[ss.site_num != site_id, "site_mean"].mean()
        other_mean = county_site[other]
        mi_loo, br_loo = (own_loo, other_mean) if c == mi else (other_mean, own_loo)
        add("leave_one_site_out", f"omit_site_{int(site_id)}", "ug/m3",
            mi_loo, br_loo, br_loo-mi_loo,
            len(ss)-1 if c == mi else len(site[site.county_fips==mi]),
            len(ss)-1 if c == br else len(site[site.county_fips==br]),
            f"Equal-weight monitor means after dropping {COUNTIES[c]} site {int(site_id)}.")

# Seasonal/monthly stability, pooled site-day values; annotate as descriptive.
monthly = prim.assign(month=prim.date_local.dt.month).groupby(["month", "county_fips"]).pm25_daily_mean.mean().unstack()
for m in range(1,13):
    if mi in monthly.columns and br in monthly.columns and m in monthly.index:
        a, b = monthly.loc[m,mi], monthly.loc[m,br]
        add("monthly_stability", f"month_{m:02d}_site_day_mean", "ug/m3", a, b, b-a,
            int(((prim.county_fips==mi)&(prim.date_local.dt.month==m)).sum()),
            int(((prim.county_fips==br)&(prim.date_local.dt.month==m)).sum()),
            "24-HR BLK AVG pooled site-days; not a countywide estimate.")

# Alternative reporting-duration summaries are sensitivity checks only, not pooled together.
for duration, g in d.groupby("sample_duration"):
    vals = {c: g.loc[g.county_fips==c,"pm25_daily_mean"] for c in (mi,br)}
    means = {c: vals[c].mean() for c in (mi,br)}
    add("duration_sensitivity", f"{duration}_row_weighted_mean", "ug/m3",
        means[mi], means[br], means[br]-means[mi], len(vals[mi]), len(vals[br]),
        "Separate reporting-duration subset; counts are rows, not independent samples; do not pool durations.")

out = pd.DataFrame(rows)
out.to_csv(OUT / "results.csv", index=False, float_format="%.6f")
print(f"Wrote {OUT/'results.csv'} ({len(out)} rows); primary 24-HR BLK AVG sites: "
      f"Miami-Dade {int((site.county_fips==mi).sum())}, Broward {int((site.county_fips==br).sum())}; "
      f"equal-site means {mi_avg:.3f}, {br_avg:.3f} ug/m3 (Broward-Miami-Dade {br_avg-mi_avg:.3f}).")
