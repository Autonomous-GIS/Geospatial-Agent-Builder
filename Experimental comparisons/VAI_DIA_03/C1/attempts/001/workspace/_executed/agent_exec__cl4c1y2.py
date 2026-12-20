import geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR']
for f in ['counties.geojson','tracts_fl.gpkg']:
 p=os.path.join(D,f)
 print('\n',f,os.path.getsize(p))
 if f.endswith('gpkg'): print(gpd.list_layers(p))
 g=gpd.read_file(p, rows=5)
 print(g.crs, len(g), list(g.columns),g.dtypes.to_dict())
 print(g.drop(columns='geometry').head().to_string(index=False))
 print(g.geom_type.value_counts())