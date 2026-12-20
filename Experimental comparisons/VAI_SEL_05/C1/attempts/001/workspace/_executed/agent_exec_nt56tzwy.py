import os, json
from pathlib import Path
base=Path(os.environ['AGENT_WORKSPACE']); base.mkdir(exist_ok=True,parents=True)
script=r'''#!/usr/bin/env python3
"""Compare 2024 county PM2.5 records without treating days/channels as sites."""
from pathlib import Path
import argparse, os, json
import numpy as np
import pandas as pd

COUNTIES = {201: "Harris", 453: "Travis"}
DURATIONS = ["1 HOUR", "24-HR BLK AVG", "24 HOUR"]
UNIT = "Micrograms/cubic meter (LC)"

def analyze(data_dir: Path, out_csv: Path):
    df = pd.read_csv(data_dir / "pm25_daily.csv")
    df["date_local"] = pd.to_datetime(df["date_local"], errors="coerce")
    x = df[(df.state_fips == 48) & df.county_fips.isin(COUNTIES) & (df.date_local.dt.year == 2024)].copy()
    # Inputs encode physical site as state/county/site_num with coordinates. POC and duration are channels,
    # not additional geographic sites. For each duration, average simultaneous POC records within site-day.
    x["site_id"] = x["state_fips"].astype(str) + ":" + x["county_fips"].astype(str) + ":" + x["site_num"].astype(str)
    rows = []
    def add(county, duration, method, value, n_records, n_site_days, n_sites, min_days, max_days, note):
        rows.append(dict(state="Texas", county=COUNTIES[county], county_fips=f"48{county:03d}", year=2024,
                         sample_duration=duration, summary_method=method, value= value,
                         units=UNIT, n_source_records=int(n_records), n_site_days=int(n_site_days), n_sites=int(n_sites),
                         min_days_per_site=min_days, max_days_per_site=max_days, interpretation=note))
    # Naive all-channel record mean retained as a sensitivity illustration, not recommended.
    for c in COUNTIES:
        a=x[x.county_fips==c]
        add(c, "ALL DURATIONS / POCs", "pooled_source_record_mean", a.pm25_daily_mean.mean(), len(a),
            a.groupby(["site_id","date_local"]).ngroups, a.site_id.nunique(),
            int(a.groupby("site_id").date_local.nunique().min()), int(a.groupby("site_id").date_local.nunique().max()),
            "Naive: mixes sample durations and weights channels/record frequency")
    for duration in DURATIONS:
        d=x[x.sample_duration==duration]
        for c in COUNTIES:
            a=d[d.county_fips==c]
            if a.empty:
                add(c,duration,"pooled_source_record_mean",np.nan,0,0,0,np.nan,np.nan,"No records")
                add(c,duration,"site_day_pooled_mean",np.nan,0,0,0,np.nan,np.nan,"No records")
                add(c,duration,"equal_site_mean_of_site_means",np.nan,0,0,0,np.nan,np.nan,"No records")
                add(c,duration,"median_site_mean",np.nan,0,0,0,np.nan,np.nan,"No records")
                continue
            # Site-day mean collapses multiple POCs so channels are not counted as independent readings.
            sd=(a.groupby(["county_fips","site_id","site_num","latitude","longitude","date_local"], as_index=False)
                  .agg(pm25_daily_mean=("pm25_daily_mean","mean"), n_source_records=("pm25_daily_mean","size"),
                       n_pocs=("poc","nunique")))
            site=sd.groupby(["county_fips","site_id","site_num"],as_index=False).agg(
                annual_site_mean=("pm25_daily_mean","mean"), n_site_days=("date_local","nunique"))
            nday=sd.date_local.nunique()
            lo,hi=int(site.n_site_days.min()),int(site.n_site_days.max())
            add(c,duration,"pooled_source_record_mean",a.pm25_daily_mean.mean(),len(a),len(sd),len(site),lo,hi,
                "Weights source rows; retains channel duplication if present")
            add(c,duration,"site_day_pooled_mean",sd.pm25_daily_mean.mean(),len(a),len(sd),len(site),lo,hi,
                "Each site-day equally weighted after averaging POCs within site-day")
            add(c,duration,"equal_site_mean_of_site_means",site.annual_site_mean.mean(),len(a),len(sd),len(site),lo,hi,
                "Recommended candidate: average each physical site's 2024 observed-day mean equally")
            add(c,duration,"median_site_mean",site.annual_site_mean.median(),len(a),len(sd),len(site),lo,hi,
                "Median physical-site 2024 observed-day mean; distributional sensitivity")
            add(c,duration,"minimum_site_mean",site.annual_site_mean.min(),len(a),len(sd),len(site),lo,hi,
                "Lowest physical-site 2024 observed-day mean; site heterogeneity")
            add(c,duration,"maximum_site_mean",site.annual_site_mean.max(),len(a),len(sd),len(site),lo,hi,
                "Highest physical-site 2024 observed-day mean; site heterogeneity")
    out=pd.DataFrame(rows)
    out.to_csv(out_csv,index=False,float_format="%.6f")
    # Diagnostic metadata saved with script outputs to permit review.
    diag={"input_records_2024_target":int(len(x)),"invalid_or_missing_pm25":int(x.pm25_daily_mean.isna().sum()),
          "negative_pm25_records":int((x.pm25_daily_mean<0).sum()),
          "rows_with_identical_site_duration_date_multiple_poc":int(x.duplicated(["site_id","sample_duration","date_local"],keep=False).sum()),
          "county_month_coverage":{},"site_month_coverage":{}}
    for c,name in COUNTIES.items():
        z=x[x.county_fips==c]
        diag["county_month_coverage"][name]={"calendar_months_with_any_data":int(z.date_local.dt.month.nunique()),
          "calendar_days_with_any_data":int(z.date_local.nunique()),"physical_sites":int(z.site_id.nunique()),
          "poc_count":int(z.poc.nunique()),"durations":z.sample_duration.value_counts().to_dict()}
        for duration in ["1 HOUR","24-HR BLK AVG"]:
            q=z[z.sample_duration==duration]
            daily=q.groupby(["site_num",q.date_local.dt.month]).date_local.nunique()
            diag["site_month_coverage"][f"{name}|{duration}"]={"site_count":int(q.site_num.nunique()),
             "site_month_cells":int(len(daily)),"days_per_site_month_min":int(daily.min()),"days_per_site_month_max":int(daily.max())}
    return out,diag

if __name__ == "__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--data-dir",type=Path,default=Path(os.environ.get("AGENT_DATA_DIR","input")))
    ap.add_argument("--output",type=Path,default=Path(os.environ.get("AGENT_WORKSPACE","."))/"results.csv")
    args=ap.parse_args()
    out,diag=analyze(args.data_dir,args.output)
    print(out[out.summary_method.isin(["pooled_source_record_mean","site_day_pooled_mean","equal_site_mean_of_site_means","median_site_mean"])].to_string(index=False))
    print("DIAGNOSTICS",json.dumps(diag,sort_keys=True))
'''
(base/'analysis.py').write_text(script)
print(base/'analysis.py')