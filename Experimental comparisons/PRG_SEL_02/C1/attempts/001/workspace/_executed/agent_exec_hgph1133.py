import os,csv,math
from pathlib import Path
import fiona,rasterio,numpy as np
from rasterio.features import rasterize
from rasterio.windows import from_bounds, Window
from rasterio.warp import transform_geom
from shapely.geometry import shape, mapping
from collections import Counter
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
with fiona.open(w/'maricopa_developed.gpkg') as v:
 feats=list(v); print('gpkg',len(feats),v.crs, v.schema['properties'])
with (w/'validation.csv').open() as f: rows=list(csv.DictReader(f))
print('csv',len(rows),'first',rows[0])
checks=Counter((r['share_in_0_1'],r['developed_le_valid'],r['area_identity_ok']) for r in rows)
print('checks',checks,'unique ids',len({r['GEOID'] for r in rows}))
print('sums',sum(int(r['valid_landcover_pixels']) for r in rows),sum(int(r['developed_pixels']) for r in rows))
# Compare gpkg values exactly with CSV, and confirm share identity.
by={r['GEOID']:r for r in rows}; mismatch=[]
for feat in feats:
 p=feat['properties']; r=by[p['GEOID']]
 if int(p['VALID_PIX'])!=int(r['valid_landcover_pixels']) or int(p['DEV_PIX'])!=int(r['developed_pixels']) or (p['DEV_SHARE'] is not None and abs(p['DEV_SHARE']-float(r['developed_share']))>1e-8): mismatch.append(p['GEOID'])
print('field mismatch',len(mismatch))
# Independent one-feature checks using its clipped source-geographic geometry transformed to raster CRS.
with rasterio.open(d/'landcover_az.tif') as ras:
 for feat in (feats[0],feats[len(feats)//2],feats[-1]):
  geom=transform_geom(fiona.open(w/'maricopa_developed.gpkg').crs,ras.crs,feat['geometry'])
  bounds=shape(geom).bounds
  win=from_bounds(*bounds,transform=ras.transform).round_offsets().round_lengths()
  r0=max(0,int(win.row_off)); c0=max(0,int(win.col_off)); r1=min(ras.height,int(win.row_off+win.height)); c1=min(ras.width,int(win.col_off+win.width))
  win=Window(c0,r0,c1-c0,r1-r0)
  a=ras.read(1,window=win); valid=ras.read_masks(1,window=win)>0
  m=rasterize([(geom,1)],out_shape=a.shape,transform=ras.window_transform(win),fill=0,all_touched=False).astype(bool)
  den=int((m&valid).sum()); num=int((m&valid&np.isin(a,[21,22,23,24])).sum())
  p=feat['properties']; print(p['GEOID'], 'independent', den,num,'stored',p['VALID_PIX'],p['DEV_PIX'], 'match',den==p['VALID_PIX'] and num==p['DEV_PIX'])
print('files',[(p.name,p.stat().st_size) for p in [w/'developed_area.py',w/'maricopa_developed.gpkg',w/'validation.csv']])
