import pandas as pd, os, numpy as np
W=os.environ['AGENT_WORKSPACE']; c=pd.read_csv(os.path.join(W,'pa_monitor_comparison.csv')); v=pd.read_csv(os.path.join(W,'site_coverage.csv'))
print('sites',len(c),'eligible',int(v.comparable.sum()),'not',int((~v.comparable).sum()))
print('means',c[['annual_mean_2023_ug_m3','annual_mean_2024_ug_m3','annual_mean_difference_2024_minus_2023_ug_m3','annual_mean_change_pct_vs_2023','paired_mmdd_mean_difference_2024_minus_2023_ug_m3']].agg(['mean','median','min','max']).round(4).to_string())
print('paired days',c.paired_mmdd_days.min(), c.paired_mmdd_days.max(), (c.paired_mmdd_days/365*100).min())
print('annual cov min/max',c.coverage_pct_2023.min(),c.coverage_pct_2024.min(),c.coverage_pct_2023.max(),c.coverage_pct_2024.max())
print('duration',c.sample_duration_codes.value_counts().to_dict())
print('change direction',int((c.annual_mean_difference_2024_minus_2023_ug_m3<0).sum()),int((c.annual_mean_difference_2024_minus_2023_ug_m3>0).sum()))
print('qualified pocs',v.n_qualifying_pocs.sum(skipna=True), 'max qual pocs',v.n_qualifying_pocs.max())
print('excluded ids',', '.join(v.loc[~v.comparable,'site_id']))
print('raw exports first lines:')
for f in ['pa_monitor_comparison.csv','site_coverage.csv']:
 print(f,open(os.path.join(W,f)).readline().strip())