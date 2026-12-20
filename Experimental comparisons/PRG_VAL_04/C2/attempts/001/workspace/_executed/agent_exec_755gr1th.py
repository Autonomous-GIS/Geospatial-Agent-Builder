import os,pandas as pd, geopandas as gpd
from pathlib import Path
b=Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(b/'acs_pa.csv',dtype={'GEOID':'string'}); g=gpd.read_file(b/'tracts_pa.gpkg',layer='tracts',columns=['STATEFP','COUNTYFP','GEOID','geometry'])
c=d[(d.state==42)&(d.county==27)]
gc=g[g.COUNTYFP=='027']
print('csv county rows/IDs',len(c),c.GEOID.nunique(),'geo count',len(gc),'unique',gc.GEOID.nunique())
print('IDs missing geometry',sorted(set(c.GEOID)-set(gc.GEOID)))
print('extra geometry',sorted(set(gc.GEOID)-set(c.GEOID)))
print('valid',gc.geometry.is_valid.sum(),'empty',gc.geometry.is_empty.sum(),'null',gc.geometry.isna().sum(),'crs',g.crs)
print('sum numer denom',c.below_poverty_est.sum(),c.poverty_universe_est.sum())
print('rate',c.below_poverty_est.sum()/c.poverty_universe_est.sum()*100)
r=c.below_poverty_est/c.poverty_universe_est
print('weighted', (r*c.poverty_universe_est).sum()/c.poverty_universe_est.sum()*100,'unweighted',r[c.poverty_universe_est>0].mean()*100)
print('num denominator zero row',c[c.poverty_universe_est==0][['GEOID','below_poverty_est']].to_dict('records'))
print('pop sum',c.total_population_est.sum())