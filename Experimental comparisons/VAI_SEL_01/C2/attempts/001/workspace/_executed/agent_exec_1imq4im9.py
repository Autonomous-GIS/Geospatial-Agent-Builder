import os,pandas as pd, geopandas as gpd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(D/'hospitals.csv'); c=gpd.read_file(D/'counties.geojson')
print('hospital statuses',h.status.value_counts(dropna=False).to_dict()); print('types',h.type.value_counts(dropna=False).to_dict()); print('states',h.state.value_counts().to_dict()); print('county counts',h.county.value_counts().head(15).to_dict())
print(c[c.GEOID.astype(str).str.zfill(5).eq('04013')][['GEOID','NAME','STATEFP','COUNTYFP']].to_string(index=False))
print('hosp fips',h.county_fips.value_counts().head(10).to_dict())
print('tract counties',gpd.read_file(D/'tracts_az.gpkg').groupby(['STATEFP','COUNTYFP']).size().sort_values(ascending=False).head(10).to_dict())
