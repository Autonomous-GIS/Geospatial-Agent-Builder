import os, geopandas as gpd, rasterio, numpy as np
from rasterio.windows import from_bounds
from rasterio.features import geometry_mask
from shapely.ops import unary_union
from shapely.geometry import mapping
base=os.environ['AGENT_DATA_DIR']; workspace=os.environ['AGENT_WORKSPACE']
county=gpd.read_file(os.path.join(base,'counties.geojson'))
county=county.loc[county.GEOID.astype(str)=='42027'].to_crs('EPSG:5070')
geom=county.geometry.iloc[0]
roads=gpd.read_file(os.path.join(base,'roads_pa.gpkg'), where="county_geoid = '42027'")
sel=roads[roads.MTFCC.isin(['S1100','S1200'])].to_crs('EPSG:5070')
print('target road features',len(sel),sel.MTFCC.value_counts().to_dict(), 'total length km',sel.geometry.length.sum()/1000)
buf=unary_union([g.buffer(1000) for g in sel.geometry if g is not None and not g.is_empty])
with rasterio.open(os.path.join(base,'landcover_pa.tif')) as ds:
 win=from_bounds(*geom.bounds, transform=ds.transform).round_offsets().round_lengths()
 win=win.intersection(rasterio.windows.Window(0,0,ds.width,ds.height)); tr=ds.window_transform(win)
 a=ds.read(1,window=win)
 county_mask=geometry_mask([mapping(geom)],out_shape=a.shape,transform=tr,invert=True,all_touched=False)
 near_mask=geometry_mask([mapping(buf)],out_shape=a.shape,transform=tr,invert=True,all_touched=False)
 valid=county_mask & (a!=ds.nodata)
 near=valid & near_mask
 far=valid & ~near_mask
 dev=np.isin(a,[21,22,23,24])
 print('window',a.shape,'valid',valid.sum(),'nodata county', (county_mask&~(a!=ds.nodata)).sum())
 for name,mask in [('near',near),('elsewhere',far)]:
  n=mask.sum();d=(mask&dev).sum()
  print(name,'cells',n,'area km2',n*900/1e6,'dev cells',d,'dev area km2',d*900/1e6,'prevalence %',d/n*100)
 print('delta pp', (near&dev).sum()/near.sum()*100-(far&dev).sum()/far.sum()*100)
 vals,cts=np.unique(a[valid],return_counts=True); print('classes',dict(zip(map(int,vals),map(int,cts))))
 print('near class counts', {int(v):int(((a==v)&near).sum()) for v in vals})
