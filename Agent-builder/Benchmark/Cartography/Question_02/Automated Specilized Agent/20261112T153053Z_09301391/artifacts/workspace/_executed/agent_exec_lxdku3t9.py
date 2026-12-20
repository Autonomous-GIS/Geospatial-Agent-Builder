import os, geopandas as gpd,pandas as pd, numpy as np
D=os.environ['AGENT_DATA_DIR']; x=gpd.read_file(os.path.join(D,'park_property_area_nta.gpkg'))
for bor in ['Brooklyn','Queens']:
 g=x[x.boroname==bor].copy(); g['pop']=pd.to_numeric(g.total_population_estimate,errors='coerce');g['coverage']=pd.to_numeric(g.park_property_fraction,errors='coerce')
 people=g[g['pop'].ge(100)]
 print('\n',bor,'pop >=100',len(people),'under5%',len(people[people.coverage<.05]),'zero',len(people[people.coverage.eq(0)]),'median',people.coverage.median(),'q25',people.coverage.quantile(.25))
 print('bottom 12 populated')
 print(people.nsmallest(12,'coverage')[['nta2020','ntaname','coverage','pop','park_property_m2']].to_string(index=False))
 print('under 5')
 print(people[people.coverage<.05].sort_values('coverage')[['nta2020','ntaname','coverage','pop']].to_string(index=False))
 fc=pd.to_numeric(g.park_property_m2)/pd.to_numeric(g.shape_area)
 print('fraction diff max',np.nanmax(np.abs(fc-g.coverage)))
 pf=gpd.read_file(os.path.join(D,'nta_population_'+bor.lower()+'.gpkg'))
 m=g.merge(pf[['nta2020','total_population_estimate']],on='nta2020',suffixes=('_park','_pop'),how='outer',indicator=True)
 print('pop join',m._merge.value_counts().to_dict(),'different',((m.total_population_estimate_park.fillna(-999)!=m.total_population_estimate_pop.fillna(-999)).sum()),'missing pop',m.total_population_estimate_pop.isna().sum())