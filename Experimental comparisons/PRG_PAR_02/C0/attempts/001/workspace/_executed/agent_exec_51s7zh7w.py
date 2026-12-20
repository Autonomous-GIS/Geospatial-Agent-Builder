import os,json,rasterio
w=os.environ['AGENT_WORKSPACE']; c=json.load(open(os.path.join(w,'grid_checks.json'))); print(json.dumps(c,indent=2))
for f in ['centre_elevation_aligned.tif','centre_landcover_aligned.tif']:
 with rasterio.open(os.path.join(w,f)) as d: print(f,d.shape,d.crs,d.transform,d.nodata,d.dtypes,d.overviews(1))
print('files',[(f,os.path.getsize(os.path.join(w,f))) for f in ['align_study_rasters.py','centre_elevation_aligned.tif','centre_landcover_aligned.tif','grid_checks.json']])