import os, geopandas as gpd, rasterio, numpy as np
from rasterio.features import rasterize
from rasterio.windows import from_bounds, Window
from shapely.ops import unary_union
D=os.environ['AGENT_DATA_DIR']
county=gpd.read_file(os.path.join(D,'counties.geojson')); county=county[county.GEOID=='42027'].to_crs(5070).iloc[0].geometry
tracts=gpd.read_file(os.path.join(D,'tracts_pa.gpkg')); tracts=tracts[(tracts.STATEFP=='42')&(tracts.COUNTYFP=='027')].copy().to_crs(5070)
print('area sqkm county',county.area/1e6,'tracts summed',tracts.geometry.area.sum()/1e6,'diff', (unary_union(tracts.geometry).area-county.area)/county.area)
print('union diff',unary_union(tracts.geometry).symmetric_difference(county).area/1e6,'overlap-area',tracts.geometry.area.sum()-unary_union(tracts.geometry).area)
with rasterio.open(os.path.join(D,'landcover_pa.tif')) as src:
 w=from_bounds(*county.bounds, transform=src.transform).round_offsets().round_lengths()
 w=Window(max(0,int(w.col_off)),max(0,int(w.row_off)),min(int(w.width),src.width-max(0,int(w.col_off))),min(int(w.height),src.height-max(0,int(w.row_off))))
 a=src.read(1,window=w); trans=src.window_transform(w); print('window',w,'array',a.shape)
 m=rasterize([(county,1)],out_shape=a.shape,transform=trans,all_touched=False,dtype='uint8').astype(bool)
 d=(a>=21)&(a<=24); print('county valid pixels',int((m&(a!=0)).sum()),'developed',int((m&d).sum()),'area acres',int((m&d).sum())*900/4046.8564224)
 # rasterize each ID; sums by pixel category
 z=rasterize([(g,int(i)) for i,g in enumerate(tracts.geometry,1)],out_shape=a.shape,transform=trans,all_touched=False,dtype='int16')
 print('inside rasterized tract',int((z>0).sum()),'county pixels',int(m.sum()),'diff',int(((z>0)!=m).sum()),'dev tract',int(((z>0)&d).sum()))
 for i, g in enumerate(tracts.GEOID,1):
  v=(z==i); print(g,int((v&d).sum()),int((v&(a!=0)).sum())) if i<=3 else None
 print('tract dev sum',int(((z>0)&d).sum()),'raw area',((z>0)&d).sum()*900/1e6)
