import os, textwrap, json
w=os.environ['AGENT_WORKSPACE']; path=os.path.join(w,'analysis.py')
code=r'''#!/usr/bin/env python3
"""Descriptive 2024 PM2.5 site summary for Allegheny County, PA.

Coverage is unique calendar dates with a finite reported daily value / 366 days.
This is deliberately a calendar-day availability proxy, NOT schedule-adjusted
QA completeness: the input has no operating schedule or validity flags.
"""
from pathlib import Path
import json, os
import numpy as np
import pandas as pd
from shapely.geometry import Point, shape

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
YEAR = 2024
FIPS_STATE, FIPS_COUNTY = 42, 3

raw = pd.read_csv(DATA / "pm25_daily.csv")
need = {"state_fips", "county_fips", "site_num", "poc", "latitude", "longitude",
        "date_local", "pm25_daily_mean", "units", "observation_count", "sample_duration"}
missing_cols = need - set(raw.columns)
if missing_cols:
    raise ValueError(f"Required columns missing: {sorted(missing_cols)}")
raw["date_local"] = pd.to_datetime(raw["date_local"], errors="coerce")
# County FIPS in the tabular source is the primary inclusion test.
county = raw[(raw.state_fips == FIPS_STATE) & (raw.county_fips == FIPS_COUNTY)].copy()
year_rows = county[county.date_local.dt.year == YEAR].copy()
if year_rows.empty:
    raise ValueError("No target-county records in requested year")

# Cross-check all site coordinates against the provided county polygon (GeoJSON is lon/lat).
geo = json.loads((DATA / "counties.geojson").read_text())
features = [f for f in geo["features"] if f.get("properties", {}).get("GEOID") == "42003"]
if len(features) != 1:
    raise ValueError(f"Expected one Allegheny County geometry, found {len(features)}")
county_geom = shape(features[0]["geometry"])
site_meta = year_rows.groupby("site_num").agg(
    latitude=("latitude", "first"), longitude=("longitude", "first"),
    n_lat=("latitude", "nunique"), n_lon=("longitude", "nunique"))
site_meta["inside_county_polygon"] = [
    county_geom.covers(Point(lon, lat)) for lat, lon in zip(site_meta.latitude, site_meta.longitude)
]
if not site_meta.inside_county_polygon.all() or (site_meta[["n_lat", "n_lon"]] > 1).any().any():
    raise ValueError("Site coordinates inconsistent or outside target county geometry")

# A row is considered an observed daily value if it is finite and non-null.
# No QA/validity flags exist in the supplied data; do not infer regulatory validity.
year_rows["value_num"] = pd.to_numeric(year_rows.pm25_daily_mean, errors="coerce")
finite = np.isfinite(year_rows.value_num)
obs = year_rows[finite].copy()
if obs.empty:
    raise ValueError("No finite reported values")

# One concentration per site-date prevents repeated POCs/durations inflating summaries.
# Select the record with the greatest observation_count; ties use 1 HOUR, then
# 24-HR BLK AVG, then 24 HOUR, then lowest POC for deterministic reconciliation.
rank = {"1 HOUR": 0, "24-HR BLK AVG": 1, "24 HOUR": 2}
obs["duration_rank"] = obs.sample_duration.map(rank).fillna(99)
obs["poc_sort"] = pd.to_numeric(obs.poc, errors="coerce").fillna(999999)
obs = obs.sort_values(["site_num", "date_local", "observation_count", "duration_rank", "poc_sort"],
                      ascending=[True, True, False, True, True], kind="mergesort")
selected = obs.drop_duplicates(["site_num", "date_local"], keep="first").copy()
expected_days = len(pd.date_range(f"{YEAR}-01-01", f"{YEAR}-12-31", freq="D"))

summary = []
for site, g in year_rows.groupby("site_num", sort=True):
    sg = selected[selected.site_num == site]
    observed_dates = obs.loc[obs.site_num == site, "date_local"].dt.normalize().nunique()
    vals = sg.value_num.astype(float)
    loc = site_meta.loc[site]
    summary.append({
        "year": YEAR, "state_fips": FIPS_STATE, "county_fips": FIPS_COUNTY,
        "site_num": int(site), "latitude": float(loc.latitude), "longitude": float(loc.longitude),
        "units": "; ".join(sorted(g.units.dropna().astype(str).unique())),
        "raw_observation_records": int(len(g)),
        "distinct_poc_count": int(g.poc.nunique()),
        "observed_days": int(observed_dates), "expected_calendar_days": int(expected_days),
        "calendar_day_coverage_pct": 100.0 * observed_dates / expected_days,
        "below_75pct_calendar_coverage": bool(100.0 * observed_dates / expected_days < 75.0),
        "selected_daily_values": int(vals.size),
        "selected_daily_mean": float(vals.mean()), "selected_daily_median": float(vals.median()),
        "selected_daily_min": float(vals.min()), "selected_daily_max": float(vals.max()),
        "nonfinite_or_null_rows": int((~np.isfinite(pd.to_numeric(g.pm25_daily_mean, errors="coerce"))).sum()),
        "unselected_duplicate_site_date_rows": int(len(obs[obs.site_num == site]) - len(sg)),
    })
out = pd.DataFrame(summary).sort_values("site_num")
assert (out.observed_days <= out.expected_calendar_days).all()
assert (out.calendar_day_coverage_pct.between(0, 100)).all()
assert (out.observed_days == out.selected_daily_values).all()
out.to_csv(OUT / "site_summary.csv", index=False, float_format="%.4f")

# Diagnostics for reproducibility and hand-checkable reconciliation.
print(f"county_2024_rows={len(year_rows)} sites={len(out)} finite_rows={len(obs)}")
print(f"expected_calendar_days={expected_days}; county_geometry=Allegheny/42003; all_sites_inside={site_meta.inside_county_polygon.all()}")
print(out[["site_num", "observed_days", "calendar_day_coverage_pct", "selected_daily_mean", "selected_daily_min", "selected_daily_max", "below_75pct_calendar_coverage"]].to_string(index=False))
'''
open(path,'w').write(code)
print(path)