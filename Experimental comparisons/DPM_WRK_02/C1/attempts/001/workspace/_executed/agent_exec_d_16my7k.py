import geopandas as gpd, os, pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_az.gpkg')
r=gpd.read_file(p, layer='roads')
print('rows',len(r),'county match', (r.county_geoid=='04013').sum(), 'county codes',r.county_geoid.value_counts().head(5).to_dict())
print('null geom',r.geometry.isna().sum(),'empty',r.geometry.is_empty.sum(),'invalid',(~r.geometry.is_valid).sum(),'types',r.geom_type.value_counts().to_dict())
print('unique linearid',r.LINEARID.nunique(),'null ids',r.LINEARID.isna().sum())
print('county bbox',r[r.county_geoid=='04013'].total_bounds)
print('versions',gpd.__version__)