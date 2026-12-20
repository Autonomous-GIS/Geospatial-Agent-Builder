import os,pandas as pd,numpy as np
from pathlib import Path
from scipy.stats import pearsonr,spearmanr
w=Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(w/'fl_evidence_coverage.csv')
for y in [2023,2024]:
 for col,label in [(f'block24_site_equal_mean_ug_m3_{y}','site'),(f'block24_site_day_weighted_mean_ug_m3_{y}','day')]:
  q=d[d[col].notna()]; print(y,label,'N',len(q),'r',pearsonr(q.poverty_rate_pct,q[col]).statistic,'rho',spearmanr(q.poverty_rate_pct,q[col]).statistic,'site days',q[f'block24_site_days_{y}'].sum())
print('dur sums rows',d[[f'pm_1h_records_{y}' for y in [2023,2024]]].sum().to_dict(),d[[f'pm_24hr_block_records_{y}' for y in [2023,2024]]].sum().to_dict(),d[[f'pm_24hr_records_{y}' for y in [2023,2024]]].sum().to_dict())
print('code mismatch by year',d[[f'county_code_mismatch_records_{y}' for y in [2023,2024]]].sum().to_dict())
