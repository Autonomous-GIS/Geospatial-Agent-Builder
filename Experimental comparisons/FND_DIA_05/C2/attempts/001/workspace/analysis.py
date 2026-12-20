#!/usr/bin/env python3
"""Rank Washington counties by 2024 PM2.5 recorded daily maxima and typical monitored values.

Inputs (read-only): pm25_daily.csv and counties.geojson in AGENT_DATA_DIR.
Outputs: results.csv in AGENT_WORKSPACE (or current directory if unset).
"""
import json, os
from pathlib import Path
import numpy as np
import pandas as pd
from shapely.geometry import Point, shape

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)
YEAR_DAYS = 366
SITE = ["state_fips", "county_fips", "site_num"]
CHANNEL_DAY = SITE + ["poc", "date"]

raw = pd.read_csv(DATA / "pm25_daily.csv")
required = set(SITE + ["poc", "latitude", "longitude", "date_local", "pm25_daily_mean",
                       "units", "observation_count", "sample_duration"])
missing = required - set(raw.columns)
if missing:
    raise ValueError(f"Missing required input columns: {sorted(missing)}")
raw["date"] = pd.to_datetime(raw["date_local"], errors="coerce")
wa = raw[(raw.state_fips == 53) & (raw.date.dt.year == 2024)].copy()
if wa.empty:
    raise ValueError("No Washington 2024 observations")
if wa.units.nunique() != 1 or wa.pm25_daily_mean.isna().any():
    raise ValueError("Unexpected units or missing concentration")
if not np.isfinite(wa.pm25_daily_mean).all():
    raise ValueError("Non-finite concentrations")

# Select explicit 24-hour daily records. If a channel/date has both 24-hour
# blocks and 24-HR BLK AVG, retain the latter once; distinct POCs remain
# separate measurements until the physical-site/day aggregation below.
valid = wa[wa.sample_duration.isin(["24-HR BLK AVG", "24 HOUR"])].copy()
if valid.empty:
    raise ValueError("No explicit 24-hour daily observations")
valid["duration_priority"] = valid.sample_duration.map({"24 HOUR": 1, "24-HR BLK AVG": 2})
valid = valid.sort_values(SITE + ["poc", "date", "duration_priority"])
valid = valid.drop_duplicates(CHANNEL_DAY, keep="last")

# Extreme: highest selected channel-specific daily value in each county.
maxima = valid.groupby("county_fips").pm25_daily_mean.max().rename("extreme_max_daily_ug_m3_lc")
max_rows = valid.merge(maxima.rename("county_max"), on="county_fips")
max_rows = max_rows[max_rows.pm25_daily_mean == max_rows.county_max]
max_ties = max_rows.groupby("county_fips").size().rename("n_max_ties")
# Stable representative only for describing the event if there is an exact tie.
max_rows = max_rows.sort_values(["county_fips", "date", "site_num", "poc"])
max_rows = max_rows.drop_duplicates("county_fips", keep="first")
max_rows = max_rows.rename(columns={"date_local": "extreme_date", "site_num": "extreme_site_num", "poc": "extreme_poc"})

# Typical: first average distinct daily channel values at a physical site/day;
# then calculate each physical site's mean over its observed days; finally
# equally average site-year means within county (no weighting by site count or POC).
site_day = valid.groupby(SITE + ["date"], as_index=False).agg(
    site_day_mean_ug_m3_lc=("pm25_daily_mean", "mean"))
site_year = site_day.groupby(SITE, as_index=False).agg(
    site_year_mean_ug_m3_lc=("site_day_mean_ug_m3_lc", "mean"),
    site_days=("date", "nunique"))
county_typ = site_year.groupby("county_fips").agg(
    typical_mean_site_year_ug_m3_lc=("site_year_mean_ug_m3_lc", "mean"),
    n_physical_sites=("site_num", "size"),
    min_site_days=("site_days", "min"),
    max_site_days=("site_days", "max"),
    site_days_total=("site_days", "sum"),
    min_site_year_completeness_pct=("site_days", lambda x: x.min() / YEAR_DAYS * 100),
    max_site_year_completeness_pct=("site_days", lambda x: x.max() / YEAR_DAYS * 100),
)
channel_counts = valid.groupby("county_fips").agg(
    n_site_poc_channels=("poc", lambda x: valid.loc[x.index, SITE + ["poc"]].drop_duplicates().shape[0]),
    n_selected_channel_days=("date", "size"))
# Pooled site-days is an alternative valid weighting, useful for monitoring-support sensitivity.
pooled = site_day.groupby("county_fips").site_day_mean_ug_m3_lc.mean().rename("pooled_site_day_mean_ug_m3_lc")
# Descriptive tail diagnostic across observed physical-site-days; not a countywide percentile.
p95 = site_day.groupby("county_fips").site_day_mean_ug_m3_lc.quantile(0.95).rename("p95_pooled_site_day_ug_m3_lc")

result = county_typ.join(maxima).join(max_ties).join(channel_counts).join(pooled).join(p95).reset_index()
result = result.merge(max_rows[["county_fips", "extreme_date", "extreme_site_num", "extreme_poc"]], on="county_fips")
site_lookup = site_year.set_index(SITE).site_year_mean_ug_m3_lc
result["extreme_site_year_mean_ug_m3_lc"] = [site_lookup.loc[(53, c, s)] for c,s in zip(result.county_fips, result.extreme_site_num)]
result["county_max_to_typical_ratio"] = result.extreme_max_daily_ug_m3_lc / result.typical_mean_site_year_ug_m3_lc
result["county_max_to_p95_site_day_ratio"] = result.extreme_max_daily_ug_m3_lc / result.p95_pooled_site_day_ug_m3_lc

geo = json.loads((DATA / "counties.geojson").read_text())
wa_features = [f for f in geo["features"] if f["properties"].get("STATEFP") == "53"]
wa_names = {int(f["properties"]["COUNTYFP"]): f["properties"]["NAME"] for f in wa_features}
wa_shapes = {int(f["properties"]["COUNTYFP"]): shape(f["geometry"]) for f in wa_features}
# Check reported county assignment using supplied point coordinates; this is an
# administrative-location check, not evidence of spatial representativeness.
site_locations = valid[SITE + ["latitude", "longitude"]].drop_duplicates()
for row in site_locations.itertuples(index=False):
    if row.county_fips not in wa_shapes or not wa_shapes[row.county_fips].covers(Point(row.longitude, row.latitude)):
        raise ValueError(f"Site coordinate outside its reported county: {row}")
result["county_name"] = result.county_fips.map(wa_names)
if result.county_name.isna().any():
    raise ValueError("County-name join failed")
result["extreme_rank"] = result.extreme_max_daily_ug_m3_lc.rank(method="min", ascending=False).astype(int)
result["typical_rank"] = result.typical_mean_site_year_ug_m3_lc.rank(method="min", ascending=False).astype(int)
result["rank_gap_extreme_minus_typical"] = result.extreme_rank - result.typical_rank
result["pooled_site_day_rank"] = result.pooled_site_day_mean_ug_m3_lc.rank(method="min", ascending=False).astype(int)

# Validation: every county has both rankings; site-day records are unique, and all
# reported site counts/support are consistent with the grouped data.
if result.county_fips.nunique() != len(result) or result[["extreme_rank", "typical_rank"]].isna().any().any():
    raise ValueError("Duplicate county or incomplete ranking")
if len(site_day) != site_day[SITE + ["date"]].drop_duplicates().shape[0]:
    raise ValueError("Site-day aggregation is not unique")
if int(result.n_physical_sites.sum()) != site_year.shape[0]:
    raise ValueError("Physical-site support count check failed")

cols = ["state_fips", "county_fips", "county_name",
        "extreme_max_daily_ug_m3_lc", "extreme_rank", "extreme_date", "extreme_site_num", "extreme_poc", "n_max_ties",
        "typical_mean_site_year_ug_m3_lc", "typical_rank", "rank_gap_extreme_minus_typical",
        "n_physical_sites", "n_site_poc_channels", "n_selected_channel_days", "site_days_total",
        "min_site_days", "max_site_days", "min_site_year_completeness_pct", "max_site_year_completeness_pct",
        "extreme_site_year_mean_ug_m3_lc", "county_max_to_typical_ratio",
        "p95_pooled_site_day_ug_m3_lc", "county_max_to_p95_site_day_ratio",
        "pooled_site_day_mean_ug_m3_lc", "pooled_site_day_rank"]
result.insert(0, "state_fips", 53)
result[cols].sort_values("extreme_rank").to_csv(OUT / "results.csv", index=False, float_format="%.4f")
print(f"Wrote {OUT / 'results.csv'}: {len(result)} counties; {site_year.shape[0]} physical sites; {len(valid)} selected channel-day records; {len(site_day)} site-days")
