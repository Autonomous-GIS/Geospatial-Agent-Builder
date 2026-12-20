# Evaluate sensitivity without two sparse coverage counties using previously generated CSV
import pandas as pd, os
from scipy.stats import pearsonr,spearmanr
x=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'fl_evidence_coverage.csv'))
z=x[(x.pm25_site_count>0)&(x.pm25_distinct_county_days>=90)]
print(len(z), pearsonr(z.pm25_mean_2023_2024_ug_m3,z.poverty_rate_pct),spearmanr(z.pm25_mean_2023_2024_ug_m3,z.poverty_rate_pct))
print('eligible site-date observations expected');
