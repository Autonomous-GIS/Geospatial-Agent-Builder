import os, geopandas as gpd,rasterio,numpy as np
from rasterio.features import rasterize
from rasterio.windows import from_bounds, Window
D=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(os.path.join(D,'counties.geojson')); c=c[c.GEOID=='42027'].to_crs(5070).geometry.iloc[0]; t=gpd.read_file(os.path.join(D,'tracts_pa.gpkg')); t=t[(t.STATEFP=='42')&(t.COUNTYFP=='027')].copy().to_crs(5070)
with rasterio.open(os.path.join(D,'landcover_pa.tif')) as s:
 w=from_bounds(*c.bounds,transform=s.transform).round_offsets().round_lengths(); w=Window(int(w.col_off),int(w.row_off),int(w.width),int(w.height)); a=s.read(1,window=w); tr=s.window_transform(w)
 cm=rasterize([(c,1)],out_shape=a.shape,transform=tr).astype(bool); dev=(a>=21)&(a<=24)
 geoms=[g.intersection(c) for g in t.geometry]
 ids=rasterize([(g,i) for i,g in enumerate(geoms,1)],out_shape=a.shape,transform=tr,dtype='int16')
 sums=np.bincount(ids[dev&cm],minlength=len(t)+1)
 print('county dev',int((dev&cm).sum()),'tract dev clipped',int(sums[1:].sum()),'unassigned county developed',int((dev&cm&(ids==0)).sum()),'assigned outside county',int((dev&(ids>0)&~cm).sum()))
 print('tract pixels',int((ids>0).sum()),'county valid',int((cm&(a!=0)).sum()),'unassigned overall landcover',int((cm&(a!=0)&(ids==0)).sum()))
 print('scale', (dev&cm).sum()/sums[1:].sum())