import pandas as pd, geopandas as gpd, os, numpy as np
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(r/'hospitals.csv'); t=gpd.read_file(r/'tracts_pa.gpkg')
print('duplicate id rows',h.hospital_id.duplicated().sum(),'null IDs',h.hospital_id.isna().sum(),'null coords',h[['latitude','longitude']].isna().any(axis=1).sum())
print('bad coord ranges',((h.latitude.abs()>90)|(h.longitude.abs()>180)).sum())
print('Centre all/open',len(h[h.county_fips==42027]), h[(h.county_fips==42027)&(h.status=='OPEN')].shape[0], h[h.county_fips==42027].status.value_counts().to_dict())
print('county names match',h[h.county_fips==42027][['county','state']].drop_duplicates().to_dict('records'))
print('study tracts',len(t[t.GEOID.str.startswith('42027')]),'unique',t[t.GEOID.str.startswith('42027')].GEOID.nunique())
print('source files details',[(x, (r/x).stat().st_size) for x in ['hospitals.csv','tracts_pa.gpkg','counties.geojson']])