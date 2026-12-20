import os, json, geopandas as gpd, rasterio, pandas as pd
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
roads=gpd.read_file(D+'/roads_az.gpkg', rows=4)
counties=gpd.read_file(D+'/counties.geojson')
with rasterio.open(D+'/landcover_az.tif') as ds:
 print('raster',ds.crs,ds.shape,ds.transform,ds.nodata,ds.count,ds.dtypes,ds.bounds)
 print('raster tags',ds.tags())
print('roads crs',roads.crs,'fields',list(roads.columns),'sample',roads.drop(columns='geometry').to_dict('records'))
# layer info full rows count
allr=gpd.read_file(D+'/roads_az.gpkg')
print('roads',allr.shape,allr.crs,allr.geom_type.value_counts().to_dict(),allr.columns.tolist())
print('county',counties.shape,counties.crs,counties.columns.tolist(),counties.drop(columns='geometry').head().to_dict('records'))
print('population sample',open(D+'/county_population.csv').read()[:1200])
state={'objective':'Identify Arizona counties with relatively limited mapped road provision using supplied roads, population, land cover and county geography; assess indicator-dependent priorities and recommend planning indicator.', 'definitions':{'population':'county population supplied; vintage/units to inspect','roads':'mapped road centerline features; class filter to inspect','spatial_support':'Arizona counties','land denominator':'land-cover-derived county land area to inspect'},'selected_method':'Compare total road length, road length per land area, and road length per resident; assess land cover classes as context and derive land density per non-water if supported.', 'required_inputs':{'roads_az.gpkg':'source input, metadata/schema pending','counties.geojson':'source input, metadata/schema pending','landcover_az.tif':'source input, metadata/schema pending','county_population.csv':'source input, metadata/schema pending'},'verified_evidence':{'input_files': [os.path.basename(x) for x in __import__('glob').glob(D+'/*')]},'completed_operations':['input file inventory'],'unresolved_assumptions':['road class eligibility and source date','population date/definition','landcover class mapping, CRS and coverage','boundary clipping and road assignment convention'],'validation_gates':['confirm CRS and units','QA geometries and class counts','county intersections without double counting','land cover class interpretation and valid area','independently validate metrics/ranks'],'next_action':'Inspect input metadata, schemas and coverage.'}
json.dump(state,open(W+'/skill_task_state.json','w'),indent=2)
