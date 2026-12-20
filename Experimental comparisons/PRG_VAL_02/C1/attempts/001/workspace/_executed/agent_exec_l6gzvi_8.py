import os,json,rasterio,numpy as np
p=os.environ['AGENT_DATA_DIR']
with rasterio.open(p+'/landcover_fl.tif') as ds:
 print('bounds',ds.bounds,'nodata',ds.nodata,'tags',ds.tags(),'bandtags',ds.tags(1),'descriptions',ds.descriptions,'units',ds.units)
 # counts window overview perhaps raster whole histogram
 print('stats',ds.statistics(1,approx=True))
 # sample unique whole using block windows
 vals={}
 for _,w in ds.block_windows(1):
  a=ds.read(1,window=w)
  u,c=np.unique(a,return_counts=True)
  for x,y in zip(u,c): vals[int(x)]=vals.get(int(x),0)+int(y)
 print('unique counts',sorted(vals.items()))
with open(p+'/counties.geojson') as f: d=json.load(f)
ft=[x for x in d['features'] if x['properties']['GEOID']=='12086']
print('target count',len(ft),'crs',d.get('crs'))
if ft: print(ft[0]['properties'],ft[0]['geometry']['type'],len(json.dumps(ft[0]['geometry'])))