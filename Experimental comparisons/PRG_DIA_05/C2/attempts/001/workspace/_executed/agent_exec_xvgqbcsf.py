import pandas as pd, geopandas as gpd, os, numpy as np
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); t=gpd.read_file(r/'tracts_az.gpkg'); h=pd.read_csv(r/'hospitals.csv')
print('tract null/geom',t.GEOID.isna().sum(),t.geometry.isna().sum(),t.geometry.is_valid.value_counts().to_dict(),'unique geoid',t.GEOID.nunique())
print('extent',t.total_bounds,'geomtype',t.geom_type.value_counts().to_dict())
print('h states',h.state.value_counts(dropna=False).head(10).to_dict(),'status',h.status.value_counts(dropna=False).to_dict())
print('hospital IDs dup',h.hospital_id.duplicated().sum(),'null coords',h[['latitude','longitude']].isna().any(axis=1).sum(),'ranges',h.latitude.min(),h.latitude.max(),h.longitude.min(),h.longitude.max())
print('AZ hospitals',len(h[h.state.eq('AZ')]),h[h.state.eq('AZ')].status.value_counts(dropna=False).to_dict())
print('open all',len(h[h.status.str.upper().eq('OPEN')]),'open AZ',len(h[(h.state.eq('AZ')) & h.status.str.upper().eq('OPEN')]))
print('fips tract',t.STATEFP.value_counts().to_dict())
