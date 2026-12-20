import os,geopandas as gpd,pandas as pd,numpy as np
D=os.environ['AGENT_DATA_DIR']; x=gpd.read_file(os.path.join(D,'park_property_area_nta.gpkg'))
for b in ['Brooklyn','Queens']:
 g=x[x.boroname==b].copy(); g['pop']=pd.to_numeric(g.total_population_estimate,errors='coerce');g['coverage']=pd.to_numeric(g.park_property_fraction,errors='coerce')
 people=g[g.pop>=100]
 print(b,'n',len(g),'pop>=100',len(people),'below5',int((people.coverage<.05).sum()),'below1',int((people.coverage<.01).sum()),'zero among people',int(people.coverage.eq(0).sum()),'median%',people.coverage.median()*100)
 print('bottom 8')
 print(people.nsmallest(8,'coverage')[['ntaname','coverage','pop']].assign(pct=lambda d:d.coverage*100).drop(columns='coverage').to_string(index=False))
 # area conversion mismatch compare fraction denominator square feet converted to m²
 area_sqft=pd.to_numeric(g.shape_area); park=pd.to_numeric(g.park_property_m2); cov=g.coverage
 calc=park/(area_sqft/10.76391041671)
 print('max abs fraction diff if ft2 converted', (calc-cov).abs().max(),'median', (calc-cov).abs().median())
 # population matches separate source
 pf=gpd.read_file(os.path.join(D,'nta_population_'+b.lower()+'.gpkg'))
 m=g[['nta2020','total_population_estimate']].merge(pf[['nta2020','total_population_estimate']],on='nta2020',suffixes=('_park','_pop'),how='outer',indicator=True)
 print('join',m._merge.value_counts().to_dict(),'population unequal',int((m.total_population_estimate_park.fillna(-999)!=m.total_population_estimate_pop.fillna(-999)).sum()))