import os, textwrap
w=os.environ['AGENT_WORKSPACE']; os.makedirs(w,exist_ok=True)
script=r'''#!/usr/bin/env python3
"""Create a descriptive 2024 PM2.5 site summary for Allegheny County, PA.

Usage: python analysis.py [--input PATH] [--output-dir PATH]
Default input is $AGENT_DATA_DIR/pm25_daily.csv; output defaults to $AGENT_WORKSPACE.
"""
import argparse
import os
from pathlib import Path
import pandas as pd

DURATIONS = {"24 HOUR", "24-HR BLK AVG"}
SITE_KEYS = ["state_fips", "county_fips", "site_num"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default=os.path.join(os.environ["AGENT_DATA_DIR"], "pm25_daily.csv"))
    parser.add_argument("--output-dir", default=os.environ.get("AGENT_WORKSPACE", "."))
    args = parser.parse_args()
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)

    # Read only the needed columns; the source can be large.
    cols = SITE_KEYS + ["poc", "latitude", "longitude", "date_local", "pm25_daily_mean", "units", "sample_duration"]
    df = pd.read_csv(args.input, usecols=cols)
    # FIPS values are numeric in this source; PA=42, Allegheny=003.
    df = df[(df.state_fips == 42) & (df.county_fips == 3)].copy()
    df["date_local"] = pd.to_datetime(df["date_local"], errors="coerce")
    df = df[df.date_local.dt.year == 2024]
    # Restrict to 24-hour observations: 1-hour-derived daily means are not
    # interchangeable with regulatory 24-hour sample concentrations.
    df = df[df.sample_duration.isin(DURATIONS)].copy()
    df["pm25_daily_mean"] = pd.to_numeric(df.pm25_daily_mean, errors="coerce")
    df = df.dropna(subset=["date_local", "pm25_daily_mean"])
    if df.empty:
        raise SystemExit("No qualifying Allegheny County 2024 24-hour observations found.")

    # POCs can yield multiple 24-hour values at one site on one date. Average
    # those values to make one equally weighted site-day; coverage counts dates,
    # not rows or POCs.
    site_day = (df.groupby(SITE_KEYS + ["date_local"], as_index=False)
                  .agg(site_day_pm25_ug_m3=("pm25_daily_mean", "mean"),
                       valid_24h_records=("pm25_daily_mean", "size")))
    site_day["quarter"] = site_day.date_local.dt.quarter
    year_days = 366
    quarter_days = {1: 91, 2: 91, 3: 92, 4: 92}
    rows = []
    for key, g in site_day.groupby(SITE_KEYS, sort=True):
        state, county, site = key
        raw = df[(df.state_fips == state) & (df.county_fips == county) & (df.site_num == site)]
        dates = g.date_local
        n = len(g)
        q_counts = g.groupby("quarter").size().to_dict()
        row = {
            "state_fips": int(state), "county_fips": int(county), "site_num": int(site),
            "latitude": raw.latitude.dropna().iloc[0] if raw.latitude.notna().any() else float("nan"),
            "longitude": raw.longitude.dropna().iloc[0] if raw.longitude.notna().any() else float("nan"),
            "units": "Micrograms/cubic meter (LC)",
            "observed_days": int(n), "calendar_days": year_days,
            "annual_coverage_pct": 100.0 * n / year_days,
            "valid_24h_records": int(g.valid_24h_records.sum()),
            "poc_count": int(raw.poc.nunique()),
            "annual_mean_ug_m3": g.site_day_pm25_ug_m3.mean(),
            "median_daily_ug_m3": g.site_day_pm25_ug_m3.median(),
            "min_daily_ug_m3": g.site_day_pm25_ug_m3.min(),
            "max_daily_ug_m3": g.site_day_pm25_ug_m3.max(),
        }
        for q in range(1, 5):
            count = int(q_counts.get(q, 0))
            row[f"q{q}_observed_days"] = count
            row[f"q{q}_coverage_pct"] = 100.0 * count / quarter_days[q]
        row["below_75pct_calendar_coverage"] = n / year_days < 0.75
        row["reporting_suitability"] = (
            "Below 75% calendar-day coverage; not suitable for annual reporting without schedule/QA review"
            if n / year_days < 0.75 else
            "Coverage screen passed (>=75% calendar days); verify QA and quarterly/scheduled completeness before reporting"
        )
        row["first_observed_date"] = dates.min().date().isoformat()
        row["last_observed_date"] = dates.max().date().isoformat()
        rows.append(row)
    summary = pd.DataFrame(rows).sort_values("site_num")
    summary.to_csv(out / "site_summary.csv", index=False, float_format="%.4f")
    print(f"Wrote {out / 'site_summary.csv'} ({len(summary)} sites)")


if __name__ == "__main__":
    main()
'''
open(os.path.join(w,'analysis.py'),'w').write(script)
print(os.path.join(w,'analysis.py'))