import geopandas as gpd, pandas as pd, os, json
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
r=gpd.read_file(root/'roads_pa.gpkg',layer='roads')
c=gpd.read_file(root/'counties.geojson')
print('roads',len(r),r.crs,r.geometry.geom_type.value_counts(dropna=False).to_dict())
print('null/empty/invalid',int(r.geometry.isna().sum()),int(r.geometry.is_empty.sum()),int((~r.geometry.is_valid).sum()))
print('id null/unique',int(r.LINEARID.isna().sum()),r.LINEARID.nunique(),'dups rows',int(r.LINEARID.duplicated().sum()))
print('road counties target values',r[r.county_geoid=='42027'].shape[0], 'state vals',r.state_code.value_counts(dropna=False).head(10).to_dict())
print('county target',c[c.GEOID=='42027'][['GEOID','NAME','STATEFP','COUNTYFP']].to_dict('records'))
print('road bounds',r.total_bounds,'county bounds',c[c.GEOID=='42027'].total_bounds)
print('county geom',c[c.GEOID=='42027'].geometry.geom_type.tolist(),'valid',c[c.GEOID=='42027'].geometry.is_valid.tolist())
print('MTFCC',r.MTFCC.value_counts(dropna=False).head(20).to_dict())
print('RTTYP',r.RTTYP.value_counts(dropna=False).to_dict())