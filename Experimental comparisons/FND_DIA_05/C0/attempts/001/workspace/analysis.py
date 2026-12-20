#!/usr/bin/env python3
"""Compare Washington's 2024 PM2.5 county rankings.

Reads pm25_daily.csv and counties.geojson from AGENT_DATA_DIR, writes
results.csv to AGENT_WORKSPACE. Rankings cover only counties with eligible monitors.
"""
from pathlib import Path
import json
import os
import pandas as pd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
YEAR_DAYS = 366  # 2024 is a leap year

# Prefer the continuous 24-hour block-average record. Where it is absent at a
# site/date, use a 24 HOUR record as a fallback. 1 HOUR is an overlapping
# representation of the continuous daily mean, not an independent daily sample.
usecols = ["state_fips", "county_fips", "site_num", "poc", "date_local",
           "pm25_daily_mean", "sample_duration"]
df = pd.read_csv(DATA / "pm25_daily.csv", usecols=usecols)
df["date_local"] = pd.to_datetime(df["date_local"], errors="coerce")
wa = df.loc[(df["state_fips"] == 53)
            & (df["date_local"] >= "2024-01-01")
            & (df["date_local"] < "2025-01-01")
            & (df["sample_duration"].isin(["24-HR BLK AVG", "24 HOUR"]))].copy()
wa["pm25_daily_mean"] = pd.to_numeric(wa["pm25_daily_mean"], errors="coerce")
wa = wa.dropna(subset=["county_fips", "site_num", "date_local", "pm25_daily_mean"])
wa["county_fips"] = wa["county_fips"].astype(int)
wa["site_num"] = wa["site_num"].astype(int)

# Prefer a block-average duration when both types exist at the same site/date;
# otherwise retain the 24 HOUR sample. POCs at one site/date are parallel
# channels, not separate county days, so average selected POCs to one site-day.
wa["duration_priority"] = wa["sample_duration"].map({"24-HR BLK AVG": 0, "24 HOUR": 1})
wa["best_duration_priority"] = wa.groupby(
    ["county_fips", "site_num", "date_local"])["duration_priority"].transform("min")
wa = wa.loc[wa["duration_priority"] == wa["best_duration_priority"]]
site_day = (wa.groupby(["county_fips", "site_num", "date_local"], as_index=False)
              .agg(site_day_pm25=("pm25_daily_mean", "mean"),
                   n_daily_records_used=("pm25_daily_mean", "size")))
# A typical value is the equal-weight mean of station-specific annual means;
# within each station, observed site-days are averaged. This avoids giving a
# county more influence merely because it has more stations or records.
site_year = (site_day.groupby(["county_fips", "site_num"], as_index=False)
                     .agg(site_year_mean=("site_day_pm25", "mean"),
                          site_days=("site_day_pm25", "size")))
typical = site_year.groupby("county_fips").agg(
    typical_mean_pm25_ug_m3=("site_year_mean", "mean"),
    n_monitoring_sites=("site_num", "nunique"),
    n_site_days=("site_days", "sum"),
).reset_index()
coverage = site_day.groupby("county_fips").agg(
    n_monitored_dates=("date_local", "nunique"),
    n_daily_records_used=("n_daily_records_used", "sum"),
).reset_index()
# Select the observed maximum of the POC-collapsed site-day values.
max_rows = (site_day.sort_values(["county_fips", "site_day_pm25", "date_local", "site_num"],
                                 ascending=[True, False, True, True])
                    .drop_duplicates("county_fips"))
maximum = max_rows[["county_fips", "site_day_pm25", "date_local", "site_num"]].rename(
    columns={"site_day_pm25": "max_site_day_pm25_ug_m3",
             "date_local": "max_date", "site_num": "max_site_num"})

# Census county polygons provide the full Washington county universe, including
# counties with no eligible monitor (which receive no rank, not an imputed zero).
with open(DATA / "counties.geojson", encoding="utf-8") as f:
    geo = json.load(f)
county_rows = []
for feat in geo.get("features", []):
    prop = feat.get("properties", {})
    if str(prop.get("STATEFP", "")).zfill(2) == "53":
        county_rows.append({"state_fips": 53,
                            "county_fips": int(prop["COUNTYFP"]),
                            "county_name": prop["NAME"]})
result = pd.DataFrame(county_rows).drop_duplicates("county_fips")
result = result.merge(typical, on="county_fips", how="left")
result = result.merge(coverage, on="county_fips", how="left")
result = result.merge(maximum, on="county_fips", how="left")
for c in ["n_monitoring_sites", "n_site_days", "n_monitored_dates", "n_daily_records_used"]:
    result[c] = result[c].fillna(0).astype(int)
result["coverage_pct"] = (result["n_monitored_dates"] / YEAR_DAYS * 100).round(1)
result["max_date"] = pd.to_datetime(result["max_date"]).dt.strftime("%Y-%m-%d")
# Descending ranks: rank 1 is the highest concentration. Unmonitored counties
# retain null ranks; rank difference is extreme-rank minus typical-rank.
mon = result["typical_mean_pm25_ug_m3"].notna()
result.loc[mon, "typical_rank"] = result.loc[mon, "typical_mean_pm25_ug_m3"].rank(
    method="min", ascending=False)
result.loc[mon, "max_rank"] = result.loc[mon, "max_site_day_pm25_ug_m3"].rank(
    method="min", ascending=False)
result["rank_shift_max_minus_typical"] = result["max_rank"] - result["typical_rank"]
for col in ["typical_rank", "max_rank", "rank_shift_max_minus_typical", "max_site_num"]:
    result[col] = pd.to_numeric(result[col], errors="coerce").astype("Int64")
result["typical_mean_pm25_ug_m3"] = result["typical_mean_pm25_ug_m3"].round(3)
result["max_site_day_pm25_ug_m3"] = result["max_site_day_pm25_ug_m3"].round(3)
result = result[["state_fips", "county_fips", "county_name",
                 "typical_mean_pm25_ug_m3", "typical_rank",
                 "max_site_day_pm25_ug_m3", "max_rank",
                 "rank_shift_max_minus_typical", "max_date", "max_site_num",
                 "n_monitoring_sites", "n_site_days", "n_monitored_dates",
                 "coverage_pct", "n_daily_records_used"]]
result.to_csv(OUT / "results.csv", index=False, na_rep="")

ranked = result.loc[mon]
if len(ranked) > 1:
    rho = ranked["typical_rank"].corr(ranked["max_rank"], method="spearman")
    mean_shift = ranked["rank_shift_max_minus_typical"].abs().mean()
    print(f"Ranked counties: {len(ranked)} of {len(result)}; Spearman rank correlation: {rho:.3f}; "
          f"mean absolute rank shift: {mean_shift:.2f}")
print(f"Wrote {OUT / 'results.csv'} ({len(result)} Washington counties; "
      f"{int(mon.sum())} with eligible monitoring data).")
