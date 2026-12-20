import pandas as pd, geopandas as gpd, os
from pathlib import Path
b=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(b/'tracts_az.gpkg'); a=pd.read_csv(b/'acs_az.csv',dtype={'GEOID':str,'state':str,'county':str,'tract':str}); h=pd.read_csv(b/'hospitals.csv')
print('Pinal geos',g[g.COUNTYFP=='021'].shape, 'GEOID unique',g.GEOID.is_unique)
print('ACS ids sample',a.GEOID.head().tolist(), 'Pinal names',a[a.county.astype(str).str.zfill(3)=='021'].shape, a[a.county.astype(str).str.zfill(3)=='021'].NAME.head().tolist())
print('acs duplicate geoid',a.GEOID.duplicated().sum(),'missing',a.GEOID.isna().sum())
print('hosp status',h.status.value_counts(dropna=False).to_dict(),'types',h.type.value_counts(dropna=False).to_dict())
print('coords missing open',h[h.status.str.upper()=='OPEN'][['latitude','longitude']].isna().any(axis=1).sum())
print('open rows',sum(h.status.str.upper()=='OPEN'), 'valid open',h[(h.status.str.upper()=='OPEN')&h.latitude.notna()&h.longitude.notna()].shape[0])
print('Pinal bounds',g[g.COUNTYFP=='021'].total_bounds)
print('ACS county values examples',a[a.NAME.str.contains('Pinal')].head(5)[['NAME','GEOID','state','county','tract']].to_string(index=False))