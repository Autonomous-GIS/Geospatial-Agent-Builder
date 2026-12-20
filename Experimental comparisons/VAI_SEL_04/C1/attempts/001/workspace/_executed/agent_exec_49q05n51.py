import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""2024 Allegheny County site-level PM2.5 availability summary.

Run: python analysis.py [input_dir] [output_dir]
Inputs are read-only; outputs are site_summary.csv and decision_note.md.
Coverage is valid observed local calendar-days / all 366 days in 2024.
"""
from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd

YEAR = 2024
STATE_FIPS, COUNTY_FIPS = 42, 3
THRESHOLD = 0.75


def main():
    data_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "input"
    out_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = data_dir / "pm25_daily.csv"
    geo_path = data_dir / "counties.geojson"

    # Confirm county code/name in the provided reference geography.
    geo = json.loads(geo_path.read_text())
    county = next((f["properties"] for f in geo["features"]
                   if f.get("properties", {}).get("GEOID") == "42003"), None)
    if county is None or county.get("NAME") != "Allegheny":
        raise ValueError("Provided counties.geojson does not identify GEOID 42003 as Allegheny")

    use = ["state_fips", "county_fips", "site_num", "poc", "latitude", "longitude",
           "date_local", "pm25_daily_mean", "units", "sample_duration"]
    selected = []
    for chunk in pd.read_csv(csv_path, usecols=use, chunksize=500_000):
        m = (chunk["state_fips"].eq(STATE_FIPS) & chunk["county_fips"].eq(COUNTY_FIPS)
             & chunk["date_local"].astype(str).str.startswith(str(YEAR)))
        if m.any():
            selected.append(chunk.loc[m].copy())
    if not selected:
        raise ValueError("No Allegheny County PM2.5 records found for 2024")
    raw = pd.concat(selected, ignore_index=True)
    raw["date_local"] = pd.to_datetime(raw["date_local"], errors="coerce").dt.normalize()
    raw["pm25_daily_mean"] = pd.to_numeric(raw["pm25_daily_mean"], errors="coerce")
    raw["valid_value"] = raw["pm25_daily_mean"].notna() & np.isfinite(raw["pm25_daily_mean"])
    # Preserve site inventory from all 2024 rows; only numeric finite values count as valid.
    valid = raw.loc[raw["valid_value"] & raw["date_local"].notna()].copy()
    if valid.empty:
        raise ValueError("No numeric finite 2024 PM2.5 observations")

    # Collapse co-located POCs/records to one site-day value so duplicate instruments
    # do not inflate annual weighting or count as extra coverage days.
    daily = (valid.groupby(["site_num", "date_local"], as_index=False)
             .agg(site_day_pm25=("pm25_daily_mean", "mean"),
                  records_on_site_day=("pm25_daily_mean", "size")))
    expected = len(pd.date_range(f"{YEAR}-01-01", f"{YEAR}-12-31", freq="D"))
    rows = []
    for site, g in daily.groupby("site_num", sort=True):
        source_site = raw.loc[raw["site_num"].eq(site)]
        days = len(g)
        coverage = days / expected
        rows.append({
            "site_id": f"42-003-{int(site):04d}",
            "state_fips": STATE_FIPS,
            "county_fips": COUNTY_FIPS,
            "site_num": int(site),
            "latitude": source_site["latitude"].dropna().mean(),
            "longitude": source_site["longitude"].dropna().mean(),
            "year": YEAR,
            "expected_calendar_days": expected,
            "valid_observed_days": days,
            "missing_calendar_days": expected - days,
            "annual_coverage_pct": round(100 * coverage, 2),
            "below_75pct_coverage": bool(coverage < THRESHOLD),
            "annual_mean_pm25_ug_m3": round(g["site_day_pm25"].mean(), 3),
            "annual_median_daily_pm25_ug_m3": round(g["site_day_pm25"].median(), 3),
            "min_observed_daily_pm25_ug_m3": round(g["site_day_pm25"].min(), 3),
            "max_observed_daily_pm25_ug_m3": round(g["site_day_pm25"].max(), 3),
            "valid_input_records": int(len(valid.loc[valid["site_num"].eq(site)])),
            "reporting_screen": ("Below 75% calendar-day screen" if coverage < THRESHOLD
                                 else "Meets 75% calendar-day screen"),
            "reporting_suitability": "Coverage screen only; official reporting not determined",
        })
    summary = pd.DataFrame(rows).sort_values("site_num")
    summary.to_csv(out_dir / "site_summary.csv", index=False)

    low = summary.loc[summary["below_75pct_coverage"]]
    low_text = (", ".join(f"{r.site_id} ({r.valid_observed_days}/{r.expected_calendar_days}, {r.annual_coverage_pct:.2f}%)"
                          for r in low.itertuples()) if len(low) else "None")
    note = f"""# 2024 Allegheny County PM2.5 site summary

## Decision

The supplied file contains records for {len(summary)} Allegheny County site(s) in 2024. **Below 75% calendar-day coverage:** {low_text}. Treat these sites as failing this simple annual coverage screen, not as automatically invalid under a particular monitoring program. Sites at or above 75% pass only this screen; none is thereby certified for regulatory or other formal reporting.

## Method and interpretation

Coverage is the number of local calendar dates with at least one numeric, finite `pm25_daily_mean`, divided by 366 expected dates (2024-01-01 through 2024-12-31, inclusive). Missing/non-numeric/infinite values do not count. The annual mean, median, minimum, and maximum are calculated from one value per site-date; where multiple records/POCs occur on a date, their arithmetic mean is used to avoid counting a date multiple times. Concentrations are in the supplied units, micrograms per cubic meter (LC). FIPS 42/003 was cross-checked against the supplied county geography.

## Reporting caveat

The source has no QA flags, operating status, explicit expected sampling schedule, or regulatory completeness metadata. Calendar-day coverage may understate availability for intentionally intermittent (e.g., scheduled filter) samplers. Conversely, passing 75% of days does not establish validity or formal reportability: the applicable schedule, quality controls, quarterly/seasonal criteria, and governing reporting rule were not provided. Therefore the CSV's reporting fields are screening labels only, and annual concentrations are descriptive observed-data summaries—not certified annual design values. Missing days were not imputed as zero. See `analysis.py` for the reproducible calculation.
"""
    if len(note.split()) > 400:
        raise ValueError("Decision note exceeds 400 words")
    (out_dir / "decision_note.md").write_text(note)

if __name__ == "__main__":
    main()
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
print('wrote',os.path.join(ws,'analysis.py'))
