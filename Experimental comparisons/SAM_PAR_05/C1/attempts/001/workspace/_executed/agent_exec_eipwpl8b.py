import os,pandas as pd,numpy as np
from scipy.stats import pearsonr,spearmanr
w=os.environ['AGENT_WORKSPACE']; m=pd.read_csv(os.path.join(w,'tract_measures.csv')); r=pd.read_csv(os.path.join(w,'results.csv'))
checks=[]
for _,row in r.iterrows():
 d=m.copy()
 if row.sample_filter=='exclude_smallest_5pct_area': d=d[d.tract_area_km2>row.area_cutoff_km2_if_filtered]
 col={'within_tract':'within_roads_km_per_km2','external_ring_500m':'ring_500m_roads_km_per_km2','external_ring_1000m':'ring_1000m_roads_km_per_km2','external_ring_2000m':'ring_2000m_roads_km_per_km2'}[row.support]
 pr=pearsonr(d.poverty_rate,d[col]).statistic; sr=spearmanr(d.poverty_rate,d[col]).statistic
 checks.append(abs(pr-row.pearson_r)<1e-7 and abs(sr-row.spearman_rho)<1e-7 and len(d)==row.n_matched_tracts)
print('Independent CSV recomputation all matched:',all(checks),'n rows',len(r))
print('note words',len(open(os.path.join(w,'decision_note.md')).read().split()))
print('files',[(f,os.path.getsize(os.path.join(w,f))) for f in ['results.csv','decision_note.md','analysis.py']])