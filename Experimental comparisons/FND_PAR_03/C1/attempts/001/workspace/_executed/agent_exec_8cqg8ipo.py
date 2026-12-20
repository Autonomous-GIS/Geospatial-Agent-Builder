# Recompute selected diagnostics by loading CSV generated
import os,pandas as pd,numpy as np
from scipy.stats import spearmanr
p=os.path.join(os.environ['AGENT_WORKSPACE'],'county_shape_sensitivity.csv'); d=pd.read_csv(p)
core=['circularity','solidity','rotated_rect_fill','elongation','perimeter_convexity']
for m in core:
 base=d[(d.scenario=='3086_raw')&(d.metric==m)].set_index('GEOID').challenge_rank
 vals=[]
 for s in d.scenario.unique():
  x=d[(d.scenario==s)&(d.metric==m)].set_index('GEOID').challenge_rank
  vals.append((s,round(spearmanr(base,x).statistic,6),int((base==x).sum()),float((base-x).abs().max())))
 print(m,vals)
print('summary rank range mean', (d[['GEOID','min_scenario_rank','max_scenario_rank']].drop_duplicates().eval('max_scenario_rank-min_scenario_rank')).mean())
print('per-scenario top list')
for s,sub in d[d.metric=='circularity'].groupby('scenario'):
 print(s, d[d.scenario==s][['GEOID','scenario_composite_rank']].drop_duplicates().sort_values('scenario_composite_rank').head(10).merge(d[['GEOID','NAME']].drop_duplicates()).NAME.tolist())
