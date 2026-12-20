import os,json,rasterio,numpy as np
p=os.environ['AGENT_DATA_DIR']
with rasterio.open(p+'/landcover_fl.tif') as ds:
 print(ds.profile); print('bounds',ds.bounds,'nodata',ds.nodata,'tags',ds.tags(),'bandtags',ds.tags(1),'cmap',list((ds.colormap(1) or {}).items())[:15])
 a=ds.read(1,masked=True); print('shape',a.shape,'dtype',a.dtype,'unique',np.unique(a.compressed(),return_counts=True))
with open(p+'/counties.geojson') as f: d=json.load(f)
ft=[x for x in d['features'] if x['properties']['GEOID']=='12086']
print('target count',len(ft))
if ft: print(ft[0]['properties'],ft[0]['geometry']['type'],len(json.dumps(ft[0]['geometry'])))
print('geo crs',d.get('crs'))
