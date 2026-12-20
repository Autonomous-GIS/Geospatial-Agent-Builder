#!/usr/bin/env python3
"""Reproducible audit of 2024 PM2.5 observations in Miami-Dade and Broward.
Reads read-only inputs from AGENT_DATA_DIR and writes results.csv in AGENT_WORKSPACE.
No network access. Daily values are not treated as independent geographic replicates.
"""
from pathlib import Path
import os, json
import numpy as np
import pandas as pd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
INPUT = DATA / "pm25_daily.csv"
GEOJSON = DATA / "counties.geojson"
COUNTIES = {11: "Broward", 86: "Miami-Dade"}
DURATIONS = ["24-HR BLK AVG", "1 HOUR", "24 HOUR"]
COLS = ["state_fips", "county_fips", "site_num", "poc", "latitude", "longitude",
        "date_local", "pm25_daily_mean", "units", "observation_count", "sample_duration"]

d = pd.read_csv(INPUT, usecols=COLS)
d["date_local"] = pd.to_datetime(d["date_local"], errors="coerce")
d = d[(d.state_fips == 12) & d.county_fips.isin(COUNTIES) &
      (d.date_local.dt.year == 2024)].copy()
d["county"] = d.county_fips.map(COUNTIES)
if d.empty or d.pm25_daily_mean.isna().any():
    raise ValueError("No valid target observations, or PM2.5 values missing")
if d.units.nunique(dropna=True) != 1:
    raise ValueError("Target observations do not have a single consistent unit")
VALUE_UNITS = str(d.units.dropna().iloc[0])

# County attribution check against supplied polygons (point coordinates are lon, lat).
# Geometry check is optional only if shapely is unavailable; the audit records its status.
geometry_check = "not_run"
try:
    from shapely.geometry import Point, shape
    with open(GEOJSON, encoding="utf-8") as f:
        gj = json.load(f)
    wanted = {"12011": "Broward", "12086": "Miami-Dade"}
    polys = {ft["properties"]["GEOID"]: shape(ft["geometry"])
             for ft in gj["features"] if ft["properties"].get("GEOID") in wanted}
    site_locs = d[["county", "site_num", "latitude", "longitude"]].drop_duplicates()
    matches = []
    for r in site_locs.itertuples(index=False):
        geoid = "12011" if r.county == "Broward" else "12086"
        matches.append(bool(polys[geoid].covers(Point(float(r.longitude), float(r.latitude)))))
    geometry_check = "all_inside" if all(matches) else "one_or_more_outside"
except ImportError:
    geometry_check = "shapely_unavailable"

# Aggregate duplicate POCs at the physical site-day level before county summaries.
def summarize(label, frame, details):
    # Method-specific site-day values; do not let multiple POCs at one site/date
    # multiply that site's geographic weight.
    sd = (frame.groupby(["county", "site_num", "date_local"], as_index=False)
          .agg(pm25_daily_mean=("pm25_daily_mean", "mean")))
    sites = (sd.groupby(["county", "site_num"]).pm25_daily_mean.mean()
             .groupby("county").mean())
    site_day = sd.groupby("county").pm25_daily_mean.mean()
    county_day = sd.groupby(["county", "date_local"]).pm25_daily_mean.mean().unstack("county")
    both = county_day.dropna(subset=["Broward", "Miami-Dade"])
    diffs = both["Miami-Dade"] - both["Broward"]
    counts = sd.groupby("county").agg(site_days=("date_local", "size"),
                                         dates=("date_local", "nunique"),
                                         sites=("site_num", "nunique"))
    rows = []
    rows.append({
        "analysis": label, "period": "2024", "method": details,
        "duration": ";".join(sorted(frame.sample_duration.dropna().unique())),
        "broward_sites": int(counts.loc["Broward", "sites"]),
        "miami_dade_sites": int(counts.loc["Miami-Dade", "sites"]),
        "broward_site_days": int(counts.loc["Broward", "site_days"]),
        "miami_dade_site_days": int(counts.loc["Miami-Dade", "site_days"]),
        "broward_dates": int(counts.loc["Broward", "dates"]),
        "miami_dade_dates": int(counts.loc["Miami-Dade", "dates"]),
        "common_dates": int(len(both)),
        "broward_site_day_mean": float(site_day.get("Broward", np.nan)),
        "miami_dade_site_day_mean": float(site_day.get("Miami-Dade", np.nan)),
        "site_day_difference_miami_minus_broward": float(site_day.get("Miami-Dade", np.nan)-site_day.get("Broward", np.nan)),
        "broward_equal_site_mean": float(sites.get("Broward", np.nan)),
        "miami_dade_equal_site_mean": float(sites.get("Miami-Dade", np.nan)),
        "equal_site_difference_miami_minus_broward": float(sites.get("Miami-Dade", np.nan)-sites.get("Broward", np.nan)),
        "mean_of_paired_daily_county_differences": float(diffs.mean()) if len(diffs) else np.nan,
        "median_of_paired_daily_county_differences": float(diffs.median()) if len(diffs) else np.nan,
        "paired_days_miami_higher": int((diffs > 0).sum()),
        "paired_days_broward_higher": int((diffs < 0).sum()),
        "paired_days_equal": int((diffs == 0).sum()),
        "excluded_site": "", "notes": details
    })
    return rows, sd, county_day

all_rows=[]
# Primary: common 24-hour block-average duration, all POCs, site-day de-duplicated.
primary = d[d.sample_duration == "24-HR BLK AVG"].copy()
primary_rows, primary_sd, primary_day = summarize(
    "primary_24hr_block", primary,
    "24-HR BLK AVG; site-day means, then unweighted site-day and equal-site summaries; POCs retained")
all_rows += primary_rows

# Method / support sensitivities. POC3 restriction has only one Miami-Dade site.
for label, mask, note in [
    ("sensitivity_1hour", d.sample_duration.eq("1 HOUR"),
     "1 HOUR records; site-day means; alternate duration/method; all POCs"),
    ("sensitivity_poc3_block", d.sample_duration.eq("24-HR BLK AVG") & d.poc.eq(3),
     "24-HR BLK AVG, POC 3 only; protocol identity restriction leaves one Miami-Dade site"),
    ("sensitivity_mixed_24hr", d.sample_duration.isin(["24-HR BLK AVG", "24 HOUR"]),
     "Both 24-hour duration labels pooled after site-day aggregation; mixed duration, sensitivity only"),
]:
    rr, _, _ = summarize(label, d[mask].copy(), note)
    all_rows += rr

# Event sensitivity (diagnostic only; no data are removed from the primary estimate).
no_jan1 = primary[primary.date_local != pd.Timestamp("2024-01-01")]
rr, _, _ = summarize("sensitivity_exclude_2024_01_01", no_jan1,
    "Primary method excluding Jan 1 only as an extreme-day sensitivity; not a corrected estimate")
all_rows += rr

# Monthly common-date paired summaries for the primary method.
month_days = primary_sd.groupby(["county", "date_local"]).pm25_daily_mean.mean().unstack("county")
month_days = month_days.dropna(subset=["Broward", "Miami-Dade"])
for m, z in month_days.groupby(month_days.index.month):
    diff = z["Miami-Dade"] - z["Broward"]
    all_rows.append({
        "analysis": "primary_month", "period": f"2024-{m:02d}",
        "method": "Primary 24-HR BLK AVG; mean of daily county site means on common dates",
        "duration": "24-HR BLK AVG", "broward_sites": np.nan, "miami_dade_sites": np.nan,
        "broward_site_days": np.nan, "miami_dade_site_days": np.nan,
        "broward_dates": int(z.shape[0]), "miami_dade_dates": int(z.shape[0]),
        "common_dates": int(z.shape[0]), "broward_site_day_mean": float(z.Broward.mean()),
        "miami_dade_site_day_mean": float(z["Miami-Dade"].mean()),
        "site_day_difference_miami_minus_broward": float(diff.mean()),
        "broward_equal_site_mean": np.nan, "miami_dade_equal_site_mean": np.nan,
        "equal_site_difference_miami_minus_broward": np.nan,
        "mean_of_paired_daily_county_differences": float(diff.mean()),
        "median_of_paired_daily_county_differences": float(diff.median()),
        "paired_days_miami_higher": int((diff > 0).sum()),
        "paired_days_broward_higher": int((diff < 0).sum()),
        "paired_days_equal": int((diff == 0).sum()), "excluded_site": "",
        "notes": "Monthly daily-mean comparison; not independent-day inference"
    })

# Leave-one-monitor-site-out using equal weight per site; useful for influence, not inference.
site_means = (primary_sd.groupby(["county", "site_num"]).pm25_daily_mean.mean())
base = site_means.groupby("county").mean()
for c in ["Broward", "Miami-Dade"]:
    for s in site_means.loc[c].index:
        remaining = site_means.loc[c].drop(index=s).mean()
        b = remaining if c == "Broward" else base["Broward"]
        m = remaining if c == "Miami-Dade" else base["Miami-Dade"]
        all_rows.append({
            "analysis": "leave_one_site_out_equal_site", "period": "2024",
            "method": "Primary 24-HR BLK AVG; annual equal-site means; one site removed from indicated county",
            "duration": "24-HR BLK AVG", "broward_sites": int(len(site_means.loc["Broward"]) - (c == "Broward")),
            "miami_dade_sites": int(len(site_means.loc["Miami-Dade"]) - (c == "Miami-Dade")),
            "broward_site_days": np.nan, "miami_dade_site_days": np.nan,
            "broward_dates": np.nan, "miami_dade_dates": np.nan, "common_dates": np.nan,
            "broward_site_day_mean": np.nan, "miami_dade_site_day_mean": np.nan,
            "site_day_difference_miami_minus_broward": np.nan,
            "broward_equal_site_mean": float(b), "miami_dade_equal_site_mean": float(m),
            "equal_site_difference_miami_minus_broward": float(m-b),
            "mean_of_paired_daily_county_differences": np.nan,
            "median_of_paired_daily_county_differences": np.nan,
            "paired_days_miami_higher": np.nan, "paired_days_broward_higher": np.nan,
            "paired_days_equal": np.nan, "excluded_site": f"{c}:{s}",
            "notes": f"Compared with other county's full equal-site mean; spatial support changes"
        })

# Basic audit facts added as a CSV row (remaining numerical fields intentionally blank).
all_rows.append({
    "analysis": "input_audit", "period": "2024", "method": "Target-county records; source metadata checks",
    "duration": ";".join(f"{k}={v}" for k,v in d.sample_duration.value_counts().items()),
    "broward_sites": int(d[d.county == "Broward"].site_num.nunique()),
    "miami_dade_sites": int(d[d.county == "Miami-Dade"].site_num.nunique()),
    "broward_site_days": np.nan, "miami_dade_site_days": np.nan,
    "broward_dates": int(d[d.county == "Broward"].date_local.nunique()),
    "miami_dade_dates": int(d[d.county == "Miami-Dade"].date_local.nunique()),
    "common_dates": np.nan, "broward_site_day_mean": np.nan, "miami_dade_site_day_mean": np.nan,
    "site_day_difference_miami_minus_broward": np.nan,
    "broward_equal_site_mean": np.nan, "miami_dade_equal_site_mean": np.nan,
    "equal_site_difference_miami_minus_broward": np.nan,
    "mean_of_paired_daily_county_differences": np.nan,
    "median_of_paired_daily_county_differences": np.nan,
    "paired_days_miami_higher": np.nan, "paired_days_broward_higher": np.nan,
    "paired_days_equal": np.nan, "excluded_site": "",
    "notes": (f"all_target_rows={len(d)}; duplicate rows at county/site/day (before method restriction)="
              f"{int(d.duplicated(['county','site_num','date_local'], keep=False).sum())}; "
              f"units={','.join(sorted(d.units.dropna().unique()))}; geometry={geometry_check}; "
              f"primary max={primary.pm25_daily_mean.max():.1f}; no QA validity fields supplied")
})

out = pd.DataFrame(all_rows)
out.insert(2, "value_units", VALUE_UNITS)
out.to_csv(OUT / "results.csv", index=False, float_format="%.6f")
print(f"Wrote {OUT / 'results.csv'} ({len(out)} rows)")
print(out[out.analysis.isin(["primary_24hr_block", "sensitivity_1hour", "sensitivity_poc3_block", "sensitivity_mixed_24hr", "sensitivity_exclude_2024_01_01"])][[
    "analysis", "broward_sites", "miami_dade_sites", "broward_site_days", "miami_dade_site_days",
    "broward_site_day_mean", "miami_dade_site_day_mean", "site_day_difference_miami_minus_broward",
    "broward_equal_site_mean", "miami_dade_equal_site_mean", "equal_site_difference_miami_minus_broward"
]].to_string(index=False))
