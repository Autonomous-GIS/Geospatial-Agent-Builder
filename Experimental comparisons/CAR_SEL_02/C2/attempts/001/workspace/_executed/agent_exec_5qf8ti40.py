import os,pandas as pd,geopandas as gpd
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
h=pd.read_csv(p/'hospitals.csv'); pop=pd.read_csv(p/'county_population.csv'); c=gpd.read_file(p/'counties.geojson')
print('states',h.state.value_counts().to_dict())
t=h[h.state.eq('TX')]
print('TX rows',len(t),'status',t.status.value_counts(dropna=False).to_dict(),'unique ids',t.hospital_id.nunique(),'unique countyfips',t.county_fips.nunique())
print('TX coord range',t.longitude.min(),t.longitude.max(),t.latitude.min(),t.latitude.max())
print('TX examples',t[['hospital_id','name','county','county_fips','latitude','longitude','status']].head(5).to_dict('records'))
print('TX duplicate IDs',t.hospital_id.duplicated().sum(),'duplicate coords',t.duplicated(['latitude','longitude']).sum())
print('TX county records',len(pop[pop.state_name.eq('Texas')]),len(c[c.STATEFP.eq('48')]), c.STATEFP.value_counts().head().to_dict())
print('pop Texas sample',pop[pop.state_name.eq('Texas')].head(2).to_dict('records'))
print('county Texas sample',c[c.STATEFP.eq('48')][['GEOID','NAME']].head(2).to_dict('records'))