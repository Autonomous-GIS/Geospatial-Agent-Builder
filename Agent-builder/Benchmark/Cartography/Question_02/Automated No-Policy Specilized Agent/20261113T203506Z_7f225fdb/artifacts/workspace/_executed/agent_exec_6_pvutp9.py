import os, pandas as pd, json
W=os.environ['AGENT_WORKSPACE']
for f in ['brooklyn_queens_park_property_coverage.png','brooklyn_queens_park_coverage_ranked.csv','skill_task_state.json']:
 p=os.path.join(W,f); print(f,os.path.exists(p),os.path.getsize(p) if os.path.exists(p) else None)
d=pd.read_csv(os.path.join(W,'brooklyn_queens_park_coverage_ranked.csv'))
print(d.groupby('boroname').size().to_dict())
print(d.groupby('boroname').apply(lambda x: {'med_popge1000':round(x.loc[x.total_population_estimate>=1000,'park_property_fraction'].median()*100,3),'under1':int((x.loc[x.total_population_estimate>=1000,'park_property_fraction']<.01).sum()),'inhabited':int((x.total_population_estimate>=1000).sum())}).to_dict())
print(d[d.nta2020.isin(['BK1401','BK1701','BK1202','BK1403','BK1502','QN0902','QN0202','QN0103','QN0905','QN0705'])][['nta2020','ntaname','cov_pct','total_population_estimate']].to_string(index=False))