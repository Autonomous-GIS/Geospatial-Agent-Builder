from pathlib import Path
import os
script=r'''#!/usr/bin/env python3
"""Harris/Travis 2024 PM2.5 comparison with site/channel-aware summaries.

Run: python analysis.py [--data-dir PATH] [--output PATH]
Inputs are read-only. Summary values are concentrations in the source's stated units.
"""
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
    x["site_id"] = x["state_fips"].astype(str) + ":" + x["county_fips"].astype(str) + ":" + x["site_num"].astype(str)
    out=[]
    def add(c, duration, method, value, records, site_days, sites, mindays, maxdays, minmonths, maxmonths, note, site_num=""):
        out.append(dict(county=COUNTIES[c], county_fips=f"48{c:03d}", site_num=site_num, year=2024,
           sample_duration=duration, summary_method=method, value=value, units=UNIT,
           n_source_records=int(records), n_site_days=int(site_days), n_sites=int(sites),
           min_days_per_site=mindays, max_days_per_site=maxdays,
           min_months_per_site=minmonths, max_months_per_site=maxmonths, interpretation=note))
    for c in COUNTIES:
        a=x[x.county_fips==c]
        ns=a.groupby("site_id").date_local.nunique()
        nm=a.groupby("site_id").date_local.apply(lambda z:z.dt.month.nunique())
        add(c,"ALL DURATIONS / POCs","pooled_source_record_mean",a.pm25_daily_mean.mean(),len(a),
            a.groupby(["site_id","date_local"]).ngroups,a.site_id.nunique(),int(ns.min()),int(ns.max()),int(nm.min()),int(nm.max()),
            "Naive sensitivity only: mixes daily sample durations and weights source-record frequency/POCs")
    for duration in DURATIONS:
        d=x[x.sample_duration==duration]
        for c in COUNTIES:
            a=d[d.county_fips==c]
            if a.empty:
                for method in ["pooled_source_record_mean","site_day_pooled_mean","equal_site_mean_of_site_means","equal_site_mean_min300_days_10months","median_site_mean","minimum_site_mean","maximum_site_mean"]:
                    add(c,duration,method,np.nan,0,0,0,np.nan,np.nan,np.nan,np.nan,"No records in this county/duration; no comparable estimate")
                continue
            # POC denotes a measurement channel, not a geographic site. Collapse concurrent POCs within
            # duration/site/local-date first; then each valid site-day receives one temporal weight.
            sd=(a.groupby(["county_fips","site_id","site_num","latitude","longitude","date_local"],as_index=False)
                  .agg(pm25_daily_mean=("pm25_daily_mean","mean"),n_source_records=("pm25_daily_mean","size"),n_pocs=("poc","nunique")))
            sd["month"]=sd.date_local.dt.month
            site=(sd.groupby(["county_fips","site_id","site_num"],as_index=False)
                    .agg(annual_site_mean=("pm25_daily_mean","mean"),n_site_days=("date_local","nunique"),n_months=("month","nunique")))
            lo,hi=int(site.n_site_days.min()),int(site.n_site_days.max())
            lm,hm=int(site.n_months.min()),int(site.n_months.max())
            add(c,duration,"pooled_source_record_mean",a.pm25_daily_mean.mean(),len(a),len(sd),len(site),lo,hi,lm,hm,
                "Weights source rows; may count co-located POC/channel records more than once")
            add(c,duration,"site_day_pooled_mean",sd.pm25_daily_mean.mean(),len(a),len(sd),len(site),lo,hi,lm,hm,
                "All site-days equally weighted after averaging concurrent POCs within site-day")
            add(c,duration,"equal_site_mean_of_site_means",site.annual_site_mean.mean(),len(a),len(sd),len(site),lo,hi,lm,hm,
                "All physical sites equally weighted; within-site mean over dates observed")
            eligible=site[(site.n_site_days>=300)&(site.n_months>=10)]
            el_ids=set(eligible.site_num)
            e_sd=sd[sd.site_num.isin(el_ids)]
            add(c,duration,"equal_site_mean_min300_days_10months",eligible.annual_site_mean.mean() if len(eligible) else np.nan,
                int(a[a.site_num.isin(el_ids)].shape[0]),len(e_sd),len(eligible),
                int(eligible.n_site_days.min()) if len(eligible) else np.nan,int(eligible.n_site_days.max()) if len(eligible) else np.nan,
                int(eligible.n_months.min()) if len(eligible) else np.nan,int(eligible.n_months.max()) if len(eligible) else np.nan,
                "Eligibility sensitivity: equal mean of station means, only sites with >=300 site-days and >=10 observed months")
            for method,val,note in [("median_site_mean",site.annual_site_mean.median(),"Median across physical-site annual means"),
                                    ("minimum_site_mean",site.annual_site_mean.min(),"Lowest physical-site annual mean"),
                                    ("maximum_site_mean",site.annual_site_mean.max(),"Highest physical-site annual mean")]:
                add(c,duration,method,val,len(a),len(sd),len(site),lo,hi,lm,hm,note)
            # Site records let readers assess station influence and monitor coverage.
            for row in site.itertuples(index=False):
                add(c,duration,"site_annual_mean",row.annual_site_mean,len(a[a.site_num==row.site_num]),row.n_site_days,1,
                    row.n_site_days,row.n_site_days,row.n_months,row.n_months,
                    "One physical site's mean of its valid daily records; not a county-wide estimate",int(row.site_num))
    res=pd.DataFrame(out)
    # Attach direct contrast to each aggregate row; site-specific rows remain without a contrast.
    res["harris_minus_travis"] = np.nan
    agg=res[res.site_num.eq("")]
    for (dur,method),grp in agg.groupby(["sample_duration","summary_method"]):
        vals=dict(zip(grp.county,grp.value))
        if "Harris" in vals and "Travis" in vals and pd.notna(vals["Harris"]) and pd.notna(vals["Travis"]):
            res.loc[grp.index,"harris_minus_travis"]=vals["Harris"]-vals["Travis"]
    res.to_csv(out_csv,index=False,float_format="%.6f")
    dup=x.duplicated(["site_id","sample_duration","date_local"],keep=False)
    diagnostics={"target_2024_source_rows":int(len(x)),"missing_values":int(x.pm25_daily_mean.isna().sum()),
      "negative_values":int((x.pm25_daily_mean<0).sum()),"rows_on_site_duration_dates_with_multiple_POCs":int(dup.sum()),
      "counties":{COUNTIES[c]:{"sites":int(x[x.county_fips==c].site_id.nunique()),"records":int((x.county_fips==c).sum()),
        "days_with_any_record":int(x[x.county_fips==c].date_local.nunique()),
        "records_by_duration":x[x.county_fips==c].sample_duration.value_counts().to_dict()} for c in COUNTIES}}
    return res,diagnostics

if __name__ == "__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--data-dir",type=Path,default=Path(os.environ.get("AGENT_DATA_DIR","input")))
    ap.add_argument("--output",type=Path,default=Path(os.environ.get("AGENT_WORKSPACE","."))/"results.csv")
    args=ap.parse_args()
    table,diag=analyze(args.data_dir,args.output)
    print(table[(table.site_num.eq(""))][["county","sample_duration","summary_method","value","harris_minus_travis","n_source_records","n_site_days","n_sites","min_days_per_site","max_days_per_site"]].to_string(index=False))
    print("DIAGNOSTICS",json.dumps(diag,sort_keys=True))
'''
Path(os.environ['AGENT_WORKSPACE'],'analysis.py').write_text(script)
