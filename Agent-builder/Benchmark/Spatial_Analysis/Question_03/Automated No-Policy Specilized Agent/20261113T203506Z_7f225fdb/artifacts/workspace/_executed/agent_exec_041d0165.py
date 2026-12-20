import os,geopandas as gpd,pandas as pd,numpy as np
D=os.environ['AGENT_DATA_DIR']
for b in ['brooklyn','queens']:
 s=gpd.read_file(os.path.join(D,f'schools_{b}.gpkg')); n=gpd.read_file(os.path.join(D,f'nta_population_{b}.gpkg'))
 coords=s.geometry.apply(lambda g:(round(g.x,6),round(g.y,6)))
 sz=coords.value_counts()
 print('\n',b,'records',len(s),'sites',len(sz),'shared-site groups',int((sz>1).sum()),'records at shared sites',int(sz[sz>1].sum()),'extra records beyond one/site',int((sz[sz>1]-1).sum()),'max group',sz.max())
 j=gpd.sjoin(s,n[['nta2020','geometry']],how='left',predicate='within')
 a=n.copy();a['school_records']=a.nta2020.map(j.groupby('nta2020').size()).fillna(0).astype(int)
 print('pop null',a.total_population_estimate.isna().sum(),'pop 0',int((a.total_population_estimate==0).sum()),'null age share',a.age65_share_pct.isna().sum())
 print('zero record pop>10k',a[(a.school_records==0)&(a.total_population_estimate>10000)][['ntaname','total_population_estimate']].to_dict('records'))
 print('population median NTA',a.total_population_estimate.median(),'record median',a.school_records.median())
