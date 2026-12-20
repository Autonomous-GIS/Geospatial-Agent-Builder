import os, json, geopandas as gpd, pandas as pd, numpy as np
W=os.environ['AGENT_WORKSPACE'];D=os.environ['AGENT_DATA_DIR']
print('files',[(f,os.path.getsize(os.path.join(W,f))) for f in os.listdir(W) if f in ['school_records_population_brooklyn_queens.png','nta_school_records_population.csv','skill_task_state.json']])
for b in ['brooklyn','queens']:
 s=gpd.read_file(os.path.join(D,f'schools_{b}.gpkg'));n=gpd.read_file(os.path.join(D,f'nta_population_{b}.gpkg'))
 j=gpd.sjoin(s,n[['nta2020','geometry']],predicate='within',how='left')
 counts=j.groupby('nta2020').size(); n['records']=n.nta2020.map(counts).fillna(0).astype(int)
 valid=n.total_population_estimate.notna()
 n['rate']=n.records/n.total_population_estimate*10000
 sub=n[valid]
 print(b,'crs',s.crs,n.crs,'records',len(s),'unique ATS',s.ATS.nunique(),'NTAs',len(n),'assigned',j.nta2020.notna().sum(),'dup join',len(j)-len(s),'validpop',valid.sum(),'nullpop records',n.loc[~valid,'records'].sum())
 print('valid population sum',sub.total_population_estimate.sum(),'valid NTA record total',sub.records.sum(),'weighted rate',sub.records.sum()/sub.total_population_estimate.sum()*10000,'median',sub.rate.median(),'minmax',sub.rate.min(),sub.rate.max())
 cc=s.geometry.apply(lambda g:(g.x,g.y)).value_counts();print('unique coords',cc.size,'shared groups',sum(cc>1),'records in shared',cc[cc>1].sum(),'max',cc.max())
print('CSV first/NA',pd.read_csv(os.path.join(W,'nta_school_records_population.csv')).head(2).to_string(index=False),pd.read_csv(os.path.join(W,'nta_school_records_population.csv')).isna().sum().to_dict())