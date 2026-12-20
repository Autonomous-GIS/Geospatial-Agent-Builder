import os, pandas as pd, geopandas as gpd
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(p/'hospitals.csv'); pop=pd.read_csv(p/'county_population.csv'); c=gpd.read_file(p/'counties.geojson')
t=h[h.state.eq('TX')].copy(); t['county_fips']=t.county_fips.astype(str).str.zfill(5)
pp=pop[pop.state_name.eq('Texas')].copy(); pp['GEOID']=pp.GEOID.astype(str).str.zfill(5)
counts=t.groupby(['county_fips','status']).size().unstack(fill_value=0)
base=pp.merge(counts,left_on='GEOID',right_index=True,how='left').fillna({'OPEN':0,'CLOSED':0})
base['rate']=base.OPEN/base.population_2024*100000
print('count summary',base.OPEN.describe(percentiles=[.25,.5,.75,.9,.95]).to_dict())
print('rate summary',base.rate.describe(percentiles=[.25,.5,.75,.9,.95]).to_dict())
print('zero count',int((base.OPEN==0).sum()),'rate values unique',base.rate.nunique())
print('top rate',base.nlargest(10,'rate')[['county_name','OPEN','population_2024','rate']].to_dict('records'))
print('top count',base.nlargest(8,'OPEN')[['county_name','OPEN','population_2024','rate']].to_dict('records'))
