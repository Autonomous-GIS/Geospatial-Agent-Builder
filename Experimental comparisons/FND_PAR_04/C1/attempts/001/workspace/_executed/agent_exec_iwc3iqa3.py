import os, rasterio, numpy as np, geopandas as gpd
p=os.environ['AGENT_DATA_DIR']
with rasterio.open(p+'/landcover_az.tif') as s:
 print(s.crs,s.width,s.height,s.res,s.count,s.nodata,s.bounds)
 print(s.tags()); print(s.tags(1))
 a=s.read(1,masked=True)
 vals,cnt=np.unique(a.compressed(),return_counts=True)
 print('classes',list(zip(vals.tolist(),cnt.tolist())))
roads=gpd.read_file(p+'/roads_az.gpkg',columns=['MTFCC','county_geoid'])
print(roads.county_geoid.value_counts().head(20).to_dict());print(roads.MTFCC.value_counts().to_dict())
print('county names',gpd.read_file(p+'/counties.geojson')[['GEOID','NAME']].query("GEOID in ['04013','04005']").to_dict('records'))