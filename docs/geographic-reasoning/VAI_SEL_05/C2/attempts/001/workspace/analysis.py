#!/usr/bin/env python3
"""Compare 2024 PM2.5 daily records at Harris and Travis County, Texas.

Reads read-only pm25_daily.csv and counties.geojson from AGENT_DATA_DIR;
writes results.csv in AGENT_WORKSPACE. Site is state/county/site_num; POC is
not treated as an independent geographic site. No population exposure model.
"""
from pathlib import Path
import os, json, math
import pandas as pd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
YEAR = 2024
COUNTIES = {201: "Harris", 453: "Travis"}  # Texas county FIPS
DURATIONS = ["24-HR BLK AVG", "1 HOUR", "24 HOUR"]
MIN_COVERAGE = 0.75

raw = pd.read_csv(DATA / "pm25_daily.csv", parse_dates=["date_local"])
raw = raw[(raw.state_fips == 48) & raw.county_fips.isin(COUNTIES)
          & (raw.date_local.dt.year == YEAR) & raw.sample_duration.isin(DURATIONS)].copy()
if raw.empty:
    raise ValueError("No target records found")
if raw.units.nunique() != 1:
    raise ValueError(f"Unexpected multiple units: {raw.units.unique()}")
units = raw.units.iloc[0]
# Collapse multiple POCs/channels at one physical site/day (only occurs for
# the sparse 24 HOUR duration); prevents counting a location twice per date.
keys = ["county_fips", "site_num", "date_local", "sample_duration"]
site_day = (raw.groupby(keys, as_index=False)
              .agg(value=("pm25_daily_mean", "mean"),
                   n_poc=("poc", "nunique"),
                   latitude=("latitude", "first"), longitude=("longitude", "first")))

# Optional geographic QA: test each distinct site coordinate against supplied
# county polygon; source county FIPS remains the analytical assignment.
geo_check = "not performed (shapely unavailable)"
try:
    from shapely.geometry import shape, Point
    gj = json.loads((DATA / "counties.geojson").read_text())
    polygons = {f["properties"]["GEOID"]: shape(f["geometry"])
                for f in gj["features"] if f["properties"].get("GEOID") in ("48201", "48453")}
    flags = []
    for (county, site), group in site_day.groupby(["county_fips", "site_num"]):
        geoid = f"48{int(county):03d}"
        if geoid not in polygons:
            flags.append(False)
        else:
            lat, lon = group.latitude.iloc[0], group.longitude.iloc[0]
            flags.append(polygons[geoid].covers(Point(lon, lat)))
    geo_check = f"{sum(flags)}/{len(flags)} site coordinates inside source-code county polygon"
except ImportError:
    pass

rows = []
def emit(indicator, duration, county, mean, n_sites, n_site_days,
         n_dates, paired_dates=None, coverage="all sites", note=""):
    rows.append({
        "year": YEAR, "sample_duration": duration, "indicator": indicator,
        "county": county, "mean_ug_m3": mean,
        "n_sites": n_sites, "n_site_days": n_site_days,
        "n_calendar_dates": n_dates, "paired_dates": paired_dates,
        "site_eligibility": coverage, "units": units, "note": note
    })

for duration in DURATIONS:
    d = site_day[site_day.sample_duration == duration].copy()
    if d.empty:
        continue
    # Two representations of the sampled network without annual filtering:
    # pool site-days (frequency weighted), or equally weight site annual means.
    all_counts = d.groupby("county_fips").agg(sites=("site_num", "nunique"),
                     site_days=("value", "size"), dates=("date_local", "nunique"))
    for c, name in COUNTIES.items():
        if c not in set(d.county_fips.unique()):
            emit("availability", duration, name, None, 0, 0, 0,
                 coverage="no records",
                 note="No observations in the supplied input for this duration/county; no contrast possible.")
    for c, name in COUNTIES.items():
        z = d[d.county_fips == c]
        if z.empty:
            continue
        emit("record_weighted_all_sites", duration, name, z.value.mean(),
             z.site_num.nunique(), len(z), z.date_local.nunique(),
             coverage="all sites; site-day weighted",
             note="Each site-day contributes once; repeated POCs collapsed by mean.")
        annual_site = z.groupby("site_num").value.mean()
        emit("equal_site_mean_all_sites", duration, name, annual_site.mean(),
             len(annual_site), len(z), z.date_local.nunique(),
             coverage="all sites; equal site weights",
             note="Includes any short/incomplete site-year; site-year means averaged equally.")

    # Apply the same annual-coverage rule within each county. 2024 has 366 days;
    # 75% requires at least 275 distinct observed dates at a physical site.
    eligible_ids = {}
    eligible_data = {}
    for c, name in COUNTIES.items():
        z = d[d.county_fips == c]
        coverage = z.groupby("site_num").date_local.nunique()
        good = coverage[coverage >= math.ceil(MIN_COVERAGE * 366)].index
        eligible_ids[c] = set(good)
        q = z[z.site_num.isin(good)].copy()
        eligible_data[c] = q
        if q.empty:
            continue
        site_means = q.groupby("site_num").value.mean()
        emit("record_weighted_eligible_sites", duration, name, q.value.mean(),
             len(site_means), len(q), q.date_local.nunique(),
             coverage=f">=75% annual dates (>=275/366); site-day weighted",
             note="Records restricted to annual-coverage-eligible physical sites.")
        emit("equal_site_annual_mean_eligible_sites", duration, name, site_means.mean(),
             len(site_means), len(q), q.date_local.nunique(),
             coverage=f">=75% annual dates (>=275/366); equal site weights",
             note="Recommended monitored-network indicator; average of eligible site annual means.")

    # Equal-site county daily means, then compare only dates represented in both
    # counties. Site means within each date prevent denser sites dominating.
    daily_parts = []
    for c, q in eligible_data.items():
        if q.empty:
            continue
        daily = q.groupby("date_local").value.mean().rename(COUNTIES[c])
        daily_parts.append(daily)
    if len(daily_parts) == 2:
        wide = pd.concat(daily_parts, axis=1).dropna()
        if not wide.empty:
            npaired = len(wide)
            for c, name in COUNTIES.items():
                emit("calendar_matched_equal_site_daily_mean", duration, name,
                     wide[name].mean(), len(eligible_ids[c]),
                     int(eligible_data[c].date_local.isin(wide.index).sum()),
                     npaired, paired_dates=npaired,
                     coverage=f">=75% annual dates; equal sites per date; common dates only",
                     note="Mean of daily county monitored-site means over shared calendar dates.")
            emit("calendar_matched_equal_site_daily_mean", duration,
                 "Harris minus Travis", (wide["Harris"] - wide["Travis"]).mean(),
                 None, None, npaired, paired_dates=npaired,
                 coverage=f">=75% annual dates; equal sites per date; common dates only",
                 note="Mean paired daily difference; not a confidence interval.")

    # County-level contrasts for common weighting policies only when both exist.
    for indicator in ["record_weighted_all_sites", "equal_site_mean_all_sites",
                      "record_weighted_eligible_sites", "equal_site_annual_mean_eligible_sites"]:
        emitted = {r["county"]: r for r in rows if r["sample_duration"] == duration and r["indicator"] == indicator and r["county"] in COUNTIES.values()}
        if all(n in emitted for n in COUNTIES.values()):
            a, b = emitted["Harris"], emitted["Travis"]
            emit(indicator, duration, "Harris minus Travis",
                 a["mean_ug_m3"] - b["mean_ug_m3"], None, None,
                 min(a["n_calendar_dates"], b["n_calendar_dates"]),
                 coverage="Harris and Travis summaries use stated policy",
                 note="Difference of county summary means; descriptive only.")

# Influence diagnostic, not the primary estimate: preserve all observations in
# the reported annual mean, but show the effect of omitting Jan 1 (a high-value
# day in Harris) from both eligible networks.
primary = site_day[site_day.sample_duration == "24-HR BLK AVG"]
jan1_means = {}
for c, name in COUNTIES.items():
    z = primary[primary.county_fips == c]
    coverage = z.groupby("site_num").date_local.nunique()
    good = coverage[coverage >= math.ceil(MIN_COVERAGE * 366)].index
    q = z[z.site_num.isin(good) & (z.date_local != pd.Timestamp("2024-01-01"))]
    sm = q.groupby("site_num").value.mean()
    jan1_means[name] = sm.mean()
    emit("equal_site_annual_mean_eligible_excluding_2024-01-01",
         "24-HR BLK AVG", name, sm.mean(), len(sm), len(q),
         q.date_local.nunique(), coverage="eligible sites; Jan 1 omitted for influence check",
         note="Sensitivity only; primary annual estimate retains the observed date.")
emit("equal_site_annual_mean_eligible_excluding_2024-01-01",
     "24-HR BLK AVG", "Harris minus Travis",
     jan1_means["Harris"] - jan1_means["Travis"], None, None, None,
     coverage="eligible sites; Jan 1 omitted for influence check",
     note="Sensitivity only; primary annual estimate retains the observed date.")

result = pd.DataFrame(rows)
result.to_csv(OUT / "results.csv", index=False, float_format="%.6f")

# Print compact run QA, useful for reproducing and for the accompanying note.
print(f"Wrote {OUT / 'results.csv'} ({len(result)} rows)")
print(f"Input rows in target year/counties/durations: {len(raw)}; site-days after POC collapse: {len(site_day)}")
print(f"Duration counts: {raw.sample_duration.value_counts().to_dict()}")
print(f"Geo QA: {geo_check}")
print(f"Target-year negatives/zeros in supplied daily values: {(raw.pm25_daily_mean < 0).sum()}/{(raw.pm25_daily_mean == 0).sum()}")
print("Primary estimates:")
print(result[(result.sample_duration == "24-HR BLK AVG") & result.indicator.isin([
    "record_weighted_eligible_sites", "equal_site_annual_mean_eligible_sites",
    "calendar_matched_equal_site_daily_mean"])][["indicator", "county", "mean_ug_m3", "n_sites", "n_site_days", "paired_dates"]].to_string(index=False))
