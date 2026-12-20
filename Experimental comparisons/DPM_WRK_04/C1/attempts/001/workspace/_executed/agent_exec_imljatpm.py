import os,csv,rasterio
w=os.environ['AGENT_WORKSPACE']
print('files',[(n,os.path.getsize(os.path.join(w,n))) for n in ['county_landcover.tif','metadata.csv','decision_note.md','analysis.py']])
print(open(os.path.join(w,'decision_note.md')).read())
with open(os.path.join(w,'metadata.csv')) as f:
 for r in csv.reader(f): print(r)
with rasterio.open(os.path.join(w,'county_landcover.tif')) as s:
 print('verify',s.crs,s.bounds,s.width,s.height,s.count,s.dtypes,s.nodata,s.compression,s.is_tiled)