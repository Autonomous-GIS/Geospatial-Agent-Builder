import geopandas as gpd, os, json
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
for fn in ['park_property_footprints_nyc.gpkg','schools_brooklyn.gpkg','nta_brooklyn.gpkg']:
 g=gpd.read_file(os.path.join(D,fn)); print(fn, g.crs.to_string(),g.geometry.is_valid.all(),g.geometry.is_empty.any(),g.geometry.geom_type.unique().tolist())
 print('columns',list(g.columns))
