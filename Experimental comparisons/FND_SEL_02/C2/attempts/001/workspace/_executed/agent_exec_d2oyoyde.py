import os, numpy as np, rasterio, geopandas as gpd
from rasterio.mask import mask
from rasterio.features import geometry_mask
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(p/'counties.geojson')
sel=g[(g.STATEFP=='12') & g.NAME.isin(['Miami-Dade','Broward','Palm Beach'])].to_crs('EPSG:5070')
with rasterio.open(p/'landcover_fl.tif') as ds:
 for _,r in sel.iterrows():
  a,t=mask(ds,[r.geometry],crop=True,all_touched=False,filled=False,indexes=1)
  inside=~geometry_mask([r.geometry],out_shape=a.shape,transform=t,all_touched=False,invert=False) # invert false mask True outside? geometry_mask returns False inside
  # rasterio mask mask is outside OR nodata
  print(r.NAME, 'center cells',int(inside.sum()),'valid center',int((inside & ~np.ma.getmaskarray(a)).sum()),'nodata center',int((inside & np.ma.getmaskarray(a)).sum()))
  print('value domain',sorted(np.unique(a.compressed()).tolist()))
