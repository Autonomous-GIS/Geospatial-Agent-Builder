import os,geopandas as gpd,pandas as pd,numpy as np
D=os.environ['AGENT_DATA_DIR']
for b in ['brooklyn','queens']:
 s=gpd.read_file(os.path.join(D,f'schools_{b}.gpkg'))
 n=gpd.read_file(os.path.join(D,f'nta_population_{b}.gpkg'))
 # points within NTA
 j=gpd.sjoin(s,n[['nta2020','ntaname','geometry']],how='left',predicate='within')
 print('\n',b,'records',len(s),'assigned',j.nta2020.notna().sum(),'unassigned',j.nta2020.isna().sum(),'multirow',len(j)-len(s))
 counts=j.groupby('nta2020').size().rename('school_records')
 a=n.join(counts,on='nta2020');a.school_records=a.school_records.fillna(0).astype(int)
 a['records_per_10k']=a.school_records/a.total_population_estimate*10000
 print('NTA n',len(a),'pop',int(a.total_population_estimate.sum()),'records',a.school_records.sum(),'weighted per10k',a.school_records.sum()/a.total_population_estimate.sum()*10000,'NTA median',a.records_per_10k.median(),'mean',a.records_per_10k.mean(),'zeros',int((a.school_records==0).sum()),'pop-zero',int(a.loc[a.school_records==0,'total_population_estimate'].sum()))
 print('pop-weighted / record ratio',a.total_population_estimate.sum()/a.school_records.sum())
 print('corr counts pop',a[['school_records','total_population_estimate']].corr().iloc[0,1], 'corr rate pop',a[['records_per_10k','total_population_estimate']].corr().iloc[0,1])
 print('highest rates',a.nlargest(7,'records_per_10k')[['ntaname','school_records','total_population_estimate','records_per_10k']].to_string(index=False))
 print('lowest nonzero',a[a.school_records>0].nsmallest(7,'records_per_10k')[['ntaname','school_records','total_population_estimate','records_per_10k']].to_string(index=False))
 print('largest population no records',a[a.school_records==0].nlargest(8,'total_population_estimate')[['ntaname','total_population_estimate']].to_string(index=False))
