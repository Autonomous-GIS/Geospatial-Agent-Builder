import os, pathlib, textwrap
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Compare 2024 daily PM2.5 summaries for Harris and Travis counties.

Reads pm25_daily.csv from AGENT_DATA_DIR and writes results.csv to
AGENT_WORKSPACE. POC records at the same physical monitoring site on a date
are averaged before site-day/site-level calculations, so colocated channels do
not get additional spatial weight.
"""
import os
from pathlib import Path
import pandas as pd

COUNTIES = {201: "Harris", 453: "Travis"}  # Texas county FIPS
DAYS_IN_2024 = 366


def main():
    data_dir = Path(os.environ["AGENT_DATA_DIR"])
    out_dir = Path(os.environ["AGENT_WORKSPACE"])
    d = pd.read_csv(data_dir / "pm25_daily.csv")
    d["date"] = pd.to_datetime(d["date_local"], errors="coerce")
    d = d.loc[(d["state_fips"] == 48) & d["county_fips"].isin(COUNTIES)
              & (d["date"].dt.year == 2024)].copy()
    if d.empty:
        raise ValueError("No 2024 Texas Harris/Travis observations found")
    if d["pm25_daily_mean"].isna().any():
        raise ValueError("Missing PM2.5 values in selected records")
    units = d["units"].dropna().unique()
    if len(units) != 1:
        raise ValueError(f"Expected one unit, found {units}")

    # Site_num is the AQS physical site identifier within county. POC is a
    # parameter occurrence/channel, not an additional geographic location.
    site_day = (d.groupby(["county_fips", "site_num", "date"], as_index=False)
                  .agg(pm25_daily_mean=("pm25_daily_mean", "mean")))
    rows = []
    for fips, county in COUNTIES.items():
        raw = d.loc[d.county_fips == fips]
        sd = site_day.loc[site_day.county_fips == fips]
        site_means = sd.groupby("site_num")["pm25_daily_mean"].mean()
        date_means = sd.groupby("date")["pm25_daily_mean"].mean()
        site_days = sd.groupby("site_num").size()
        coverage = site_days / DAYS_IN_2024
        common = dict(county=county, county_fips=f"48{fips:03d}",
                      units=units[0], record_count=len(raw),
                      site_count=raw.site_num.nunique(), site_day_count=len(sd),
                      date_count=sd.date.nunique(),
                      mean_site_days_per_site=site_days.mean(),
                      min_site_days=int(site_days.min()),
                      max_site_days=int(site_days.max()),
                      min_site_coverage_pct=coverage.min()*100,
                      max_site_coverage_pct=coverage.max()*100)
        metrics = [
            ("pooled_record_mean", raw.pm25_daily_mean.mean(),
             "All source POC-date rows pooled; frequency/POC weighted"),
            ("pooled_record_median", raw.pm25_daily_mean.median(),
             "Median of all source POC-date rows"),
            ("site_day_weighted_mean", sd.pm25_daily_mean.mean(),
             "POCs averaged within site-date, then all site-days pooled"),
            ("site_day_weighted_median", sd.pm25_daily_mean.median(),
             "POCs averaged within site-date, then median of site-days"),
            ("equal_site_mean_of_annual_means", site_means.mean(),
             "Recommended: annual mean at each site, then equal-weight sites"),
            ("median_of_site_annual_means", site_means.median(),
             "Median across monitoring-site annual means"),
            ("mean_of_daily_available_site_means", date_means.mean(),
             "Each date: mean of available site-day values; then dates equally weighted"),
            ("minimum_site_annual_mean", site_means.min(),
             "Lowest annual mean among monitored sites; not a county minimum"),
            ("maximum_site_annual_mean", site_means.max(),
             "Highest annual mean among monitored sites; not a county maximum"),
        ]
        for name, value, method in metrics:
            rows.append({**common, "indicator": name, "value": value,
                         "method": method})
    result = pd.DataFrame(rows)
    # Stable, readable output and validation of both target counties.
    order = {name: i for i, name in enumerate(COUNTIES.values())}
    result["_order"] = result.county.map(order)
    result = result.sort_values(["_order", "indicator"]).drop(columns="_order")
    out_dir.mkdir(parents=True, exist_ok=True)
    result.to_csv(out_dir / "results.csv", index=False, float_format="%.6f")
    assert set(result.county) == {"Harris", "Travis"}
    assert result.groupby("county").site_count.first().to_dict() == {"Harris": 10, "Travis": 3}
    print(f"Wrote {len(result)} summary rows to {out_dir / 'results.csv'}")


if __name__ == "__main__":
    main()
'''
(w/'analysis.py').write_text(script)
print('written')