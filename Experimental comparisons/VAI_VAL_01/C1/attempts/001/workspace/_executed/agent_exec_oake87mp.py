import os,pandas as pd
W=os.environ['AGENT_WORKSPACE']; p=os.path.join(W,'fl_evidence_coverage.csv'); d=pd.read_csv(p)
print(d.shape,d.county.nunique(),d.eligible_2023_comparison_75pct_days.sum(),d.pm_monitor_available_any_year.sum())
print(d[['county','county_name','acs_tract_count','poverty_universe_est','below_poverty_est','poverty_rate_pct','pm2023_days_covered','pm2023_site_balanced_mean_ug_m3','pm2024_days_covered','pm_site_point_county_mismatch_site_count']].head(3).to_string(index=False))
print('missing poverty',d.poverty_rate_pct.isna().sum(),'missing PM 2023',d.pm2023_record_count.isna().sum(),'2024',d.pm2024_record_count.isna().sum())
print('files',[(f,os.path.getsize(os.path.join(W,f))) for f in ['fl_evidence_coverage.csv','inference_assessment.md']])