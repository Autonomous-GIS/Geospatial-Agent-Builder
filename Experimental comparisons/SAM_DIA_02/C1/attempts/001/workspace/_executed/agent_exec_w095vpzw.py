import pandas as pd, os
W=os.environ['AGENT_WORKSPACE']; c=pd.read_csv(os.path.join(W,'pa_monitor_comparison.csv')); v=pd.read_csv(os.path.join(W,'site_coverage.csv'))
print(c.columns.tolist()); print(v.columns.tolist()); print(c[['site_id','comparison_poc','sample_duration_codes','valid_site_days_2023','valid_site_days_2024','paired_mmdd_days','annual_mean_difference_2024_minus_2023_ug_m3']].head().to_string(index=False));
print('min coverage/pairs',c.coverage_pct_2023.min(),c.coverage_pct_2024.min(),c.paired_mmdd_days.min()); print('coverage comparable',v.comparable.sum(),v.shape)
print('annual delta stats',c.annual_mean_difference_2024_minus_2023_ug_m3.describe().round(4).to_dict(), 'down',sum(c.annual_mean_difference_2024_minus_2023_ug_m3<0))
print(v[v.site_id=='42-069-2006'].to_string(index=False))