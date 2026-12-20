import os,json,numpy as np,rasterio
from rasterio.features import geometry_window, rasterize
from rasterio.windows import Window
from shapely.geometry import shape,mapping
from shapely.ops import transform as shp_transform
from pyproj import Transformer
from math import ceil
inp=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
d=json.load(open(os.path.join(inp,'counties.geojson')))
features={f['properties']['NAME']:f for f in d['features'] if f['properties']['NAME'] in ['Miami-Dade','Broward','Palm Beach']}
with rasterio.open(os.path.join(inp,'landcover_fl.tif')) as src:
 tf=Transformer.from_crs('OGC:CRS84',src.crs,always_xy=True).transform
 for name in ['Miami-Dade','Broward','Palm Beach']:
  f=features[name]; geom=shp_transform(tf,shape(f['geometry']))
  win=geometry_window(src,[mapping(geom)],pad_x=0,pad_y=0).round_offsets().round_lengths()
  arr=src.read(1,window=win)
  tr=src.window_transform(win)
  inside=rasterize([(mapping(geom),1)],out_shape=arr.shape,transform=tr,fill=0,dtype='uint8').astype(bool)
  selected=arr[inside]
  valid=selected!=src.nodata
  dev=np.isin(selected,[21,22,23,24])
  nvalid=int(valid.sum()); ndev=int(dev.sum()); nwater=int((selected==11).sum())
  ca=f['properties']['CENSUSAREA']
  land_km2=ca*2.589988110336
  dev_km2=ndev*900/1e6
  share=dev_km2/land_km2*100
  print(name,'pixel counts total valid dev water',len(selected),nvalid,ndev,nwater,'land km2',land_km2,'dev km2',dev_km2,'share',share,'valid km2',nvalid*.0009)
