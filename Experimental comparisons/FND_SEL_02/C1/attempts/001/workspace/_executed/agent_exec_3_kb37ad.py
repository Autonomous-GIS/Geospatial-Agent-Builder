import geopandas as gpd, rasterio, numpy as np, os
from pathlib import Path
from rasterio.windows import from_bounds
from rasterio.features import geometry_mask
root=Path(os.environ['AGENT_DATA_DIR']); counties=gpd.read_file(root/'counties.geojson')
sel=counties[(counties.STATEFP=='12') & counties.NAME.isin(['Miami-Dade','Broward','Palm Beach'])].copy()
with rasterio.open(root/'landcover_fl.tif') as src:
 sel=sel.to_crs(src.crs)
 print('raster CRS',src.crs,'pixel size',src.res)
 for _,r in sel.iterrows():
  minx,miny,maxx,maxy=r.geometry.bounds
  w=from_bounds(minx,miny,maxx,maxy,src.transform).round_offsets().round_lengths()
  w=w.intersection(rasterio.windows.Window(0,0,src.width,src.height))
  arr=src.read(1,window=w)
  tr=src.window_transform(w)
  inside=geometry_mask([r.geometry.__geo_interface__],out_shape=arr.shape,transform=tr,invert=True,all_touched=False)
  vals,cnts=np.unique(arr[inside],return_counts=True)
  print(r.NAME, 'window shape',arr.shape,'included cells',inside.sum(),'classes',dict(zip(vals.tolist(),cnts.tolist())))
