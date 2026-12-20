import pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
r=Path('/tmp/gis_run_3nd1jyz6/input')
df=pd.read_csv(r/'hospitals.csv'); c=gpd.read_file(r/'counties.geojson')
tx=c[(c.STATEFP=='48')]
print(tx[['GEOID','NAME','COUNTYFP']].to_string(index=False))
print('records TX',len(df[df.state=='TX']), 'fips',df[df.state=='TX'].county_fips.value_counts().head(15).to_dict())
print('ID duplicates',df.hospital_id.duplicated().sum(),'exact coords dup',df.duplicated(['latitude','longitude']).sum(),'missing',df[['latitude','longitude']].isna().any(axis=1).sum())
print(df[df.county_fips==48201][['hospital_id','name','county','status','latitude','longitude','beds']].to_string(index=False))