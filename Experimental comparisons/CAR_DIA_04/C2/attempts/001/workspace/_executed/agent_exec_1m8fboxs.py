import os, geopandas as gpd,pandas as pd,numpy as np,pathlib
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(r/'tracts_az.gpkg'); d=pd.read_csv(r/'acs_az.csv',dtype={'GEOID':str})
print(d[['state','county']].drop_duplicates().shape, d.groupby('county').size().sort_values(ascending=False).head())
d['GEOID11']=d.GEOID.str.zfill(11)
print('csv geoid len',d.GEOID.str.len().value_counts().to_dict(),'geo unique',d.GEOID11.nunique(),'geom unique',g.GEOID.nunique())
print('Pima rows',len(d[d.county==19]),'Pima geoid examples',d[d.county==19][['GEOID','GEOID11','NAME','poverty_universe_est','below_poverty_est']].head().to_string(index=False))
print('match',d.GEOID11.isin(g.GEOID).sum(),'pima geo',((g.STATEFP=='04')&(g.COUNTYFP=='019')).sum())
p=d[d.county==19].copy()
p['rate']=p.below_poverty_est/p.poverty_universe_est*100
print(p[['poverty_universe_est','below_poverty_est','rate']].describe(percentiles=[.1,.25,.5,.75,.9]).to_string())
print('nulls',p.isna().sum().to_dict(),'nonpositive universe',(p.poverty_universe_est<=0).sum(),'below>univ',(p.below_poverty_est>p.poverty_universe_est).sum(),'rounded ambiguity')
