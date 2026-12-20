import os,csv,math,json
from pathlib import Path
import numpy as np,rasterio
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds,Window,transform as win_transform
from rasterio.warp import transform_geom
from collections import Counter
w=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
rows=list(csv.DictReader((w/'results.csv').open()))
by={}
for x in rows: by.setdefault(x['county'],[]).append(x)
print('CSV rows',len(rows),'columns',list(rows[0]))
for c,items in by.items():
 counts=[int(x['pixel_count']) for x in items]; shares=[float(x['share']) for x in items]
 print(c,'classes',len(items),'pixels',sum(counts),'share_sum',sum(shares),'range',min(shares),max(shares))
# Independent direct single-crop reference for each county
fc=json.loads((data/'counties.geojson').read_text())
with rasterio.open(data/'landcover_pa.tif') as src:
 for f in fc['features']:
  p=f['properties']; name=p['NAME']
  if p['GEOID'] not in ('42027','42003'): continue
  g=transform_geom('OGC:CRS84',src.crs,f['geometry'],precision=-1)
  l,b,r,t=rasterio.features.bounds(g); rw=from_bounds(l,b,r,t,transform=src.transform)
  c0=max(0,math.floor(rw.col_off));r0=max(0,math.floor(rw.row_off));c1=min(src.width,math.ceil(rw.col_off+rw.width));r1=min(src.height,math.ceil(rw.row_off+rw.height))
  win=Window(c0,r0,c1-c0,r1-r0)
  a=src.read(1,window=win,masked=True)
  inside=geometry_mask([g],out_shape=a.shape,transform=win_transform(win,src.transform),all_touched=False,invert=True)
  valid=inside & ~np.ma.getmaskarray(a)
  vals,nums=np.unique(a.data[valid],return_counts=True)
  ref={int(v):int(n) for v,n in zip(vals,nums)}
  got={int(x['class_code']):int(x['pixel_count']) for x in by[name]}
  print('reference',name,'exact_match',got==ref,'valid',int(valid.sum()),'mismatch',[(k,got.get(k),ref.get(k)) for k in set(got)|set(ref) if got.get(k)!=ref.get(k)])