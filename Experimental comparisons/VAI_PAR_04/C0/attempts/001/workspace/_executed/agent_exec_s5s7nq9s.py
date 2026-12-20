import rasterio, numpy as np, os,json
from rasterio.mask import mask
from rasterio.warp import transform_geom
from collections import Counter
p=os.path.join(os.environ['AGENT_DATA_DIR'],'landcover_az.tif')
gj=json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
f=next(f for f in gj['features'] if f['properties'].get('GEOID')=='04005')
with rasterio.open(p) as ds:
 g=transform_geom('OGC:CRS84',ds.crs,f['geometry'])
 a, tr=mask(ds,[g],crop=True,filled=True)
 vals,cts=np.unique(a[0],return_counts=True)
 print(a.shape, list(zip(vals.tolist(),cts.tolist())))
 print('inside valid',cts[vals!=0].sum(),'zeros',cts[vals==0].sum())
 developed= np.isin(a[0],[21,22,23,24])
 water=(a[0]==11)
 valid=a[0]!=0
 print('developed',developed.sum(),'water',water.sum(),'all denominator',valid.sum(),'nonwater', (valid&~water).sum())
 print('pct',developed.sum()/valid.sum()*100, developed.sum()/(valid&~water).sum()*100)
