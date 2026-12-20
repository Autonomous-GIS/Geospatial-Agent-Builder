import os,json,pandas as pd,numpy as np
W=os.environ['AGENT_WORKSPACE']; D=os.environ['AGENT_DATA_DIR']
s=json.load(open(os.path.join(W,'skill_task_state.json')))
d=pd.read_csv(os.path.join(W,'brooklyn_park_property_screen.csv'))
print('state population',s['verified_evidence']['Brooklyn NTA join'])
print('csv shape/columns',d.shape,d.columns.tolist())
print('duplicates',d.nta2020.duplicated().sum(),'pop rows',d.total_population_estimate.notna().sum())
print('medians',d[['park_property_fraction_pct','m2_per_person','within_300m_pct','within_400m_pct','within_500m_pct','within_800m_pct']].median().to_dict())
ids=['BK1401','BK1701','BK1202','BK1403','BK1101','BK1703']
x=d.set_index('nta2020').loc[ids].copy()
print('six pop sum',x.total_population_estimate.sum())
print(x[['ntaname','total_population_estimate','park_property_m2','park_property_fraction_pct','m2_per_person','within_300m_pct','within_400m_pct','within_500m_pct','within_800m_pct']].to_string())
# independent bottom-ten rank intersection
for c in ['m2_per_person','within_400m_pct']:
 d[c+'_rank_check']=d[c].rank(method='min')
print('intersection bottom10',sorted(set(d.nsmallest(10,'m2_per_person').nta2020)&set(d.nsmallest(10,'within_400m_pct').nta2020)))
print('workspace artifact exists',os.path.getsize(os.path.join(W,'brooklyn_park_property_screen.csv')))
