import os, json, geopandas as gpd, rasterio
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
for fn in ['conestoga_outlet.gpkg','H02_regional.gpkg']:
 p=D/fn
 print('\n',fn)
 import fiona
 print('layers',fiona.listlayers(p))
 for layer in fiona.listlayers(p):
  g=gpd.read_file(p,layer=layer)
  print(layer,'n',len(g),'crs',g.crs,'geom',g.geom_type.value_counts().to_dict(),'bounds',g.total_bounds)
  print('cols',list(g.columns))
  print(g.drop(columns='geometry').head(10).to_string(index=False))
with rasterio.open(D/'H01_lancaster_dem.tif') as ds:
 print('\nDEM',ds.crs,ds.bounds,ds.width,ds.height,ds.res,ds.nodata,ds.dtypes)
state={'objective':'Assess supplied hydrologic reference units relevant to drainage at Conestoga River outlet and whether available boundaries establish complete upstream contributing area; provide map distinguishing mapped units from outlet-specific watershed.','definitions':{'outlet':'feature in supplied conestoga_outlet.gpkg, to inspect','reference_units':'polygons supplied in H02_regional.gpkg','watershed':'outlet-specific upstream drainage area; distinct from standard mapped hydrologic unit boundary'},'selected_method':'Inspect supplied vector/raster metadata and attributes; spatially relate outlet to mapped hydrologic unit polygons; map supplied boundaries and outlet; assess completeness without asserting DEM watershed unless outlet/DEM delineation is validated.','required_inputs':[],'verified_evidence':[],'completed_operations':[],'unresolved_assumptions':[],'validation_gates':[],'next_action':'Inspect layers, schemas, geometries, CRS and DEM coverage.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
