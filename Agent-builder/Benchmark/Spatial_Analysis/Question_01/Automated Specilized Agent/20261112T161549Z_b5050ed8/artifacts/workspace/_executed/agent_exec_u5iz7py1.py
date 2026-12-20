import os,json,geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
print(open(os.path.join(D,'nta_population_brooklyn.gpkg.metadata.json')).read())
for fn in ['park_property_footprints_nyc.gpkg','park_property_area_nta.gpkg','nta_population_brooklyn.gpkg']:
 x=gpd.read_file(os.path.join(D,fn)); print('\n',fn, x.shape, x.crs)
 print(x.columns.tolist())
 for c in x.columns:
  if c!='geometry' and x[c].dtype=='object' and x[c].notna().any():
   vals=x[c].dropna().astype(str).unique()
   if len(vals)<12: print(c, vals[:12])
 print(x.head(2).drop(columns='geometry').to_string(index=False)[:5000])