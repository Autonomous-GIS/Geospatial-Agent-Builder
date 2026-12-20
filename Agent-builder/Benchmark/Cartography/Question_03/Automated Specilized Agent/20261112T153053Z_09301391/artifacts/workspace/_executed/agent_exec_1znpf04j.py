import geopandas as gpd, os, json
D=os.environ['AGENT_DATA_DIR']
for fn in ['nta_population_brooklyn.gpkg','park_property_area_nta.gpkg']:
 p=os.path.join(D,fn); print('\n',fn,os.path.getsize(p))
 g=gpd.read_file(p); print(g.shape,g.crs,g.columns.tolist()); print(g.head(3).drop(columns='geometry').to_string(index=False)); print(g.geom_type.value_counts().to_dict())
meta=os.path.join(D,'nta_population_brooklyn.gpkg.metadata.json'); print('\nMETA',open(meta).read()[:5000])