import os, json, rasterio, numpy as np, geopandas as gpd
from rasterio.warp import transform_geom
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds
D=os.environ['AGENT_DATA_DIR']
g=gpd.read_file(os.path.join(D,'counties.geojson'))
r=g[g.NAME.str.lower()=='centre']
print('matches',len(r)); print(r[['GEOID','NAME','STATEFP','COUNTYFP']].to_string(index=False))
with rasterio.open(os.path.join(D,'landcover_pa.tif')) as ds:
 geom=r.to_crs(ds.crs).geometry.iloc[0]
 print('geom bounds',geom.bounds,'valid',geom.is_valid, 'area',geom.area)
 w=from_bounds(*geom.bounds,transform=ds.transform).round_offsets().round_lengths()
 print('window',w,'shape',w.height,w.width)
 arr=ds.read(1,window=w)
 print('values',np.unique(arr,return_counts=True))
 m=geometry_mask([geom.__geo_interface__],out_shape=arr.shape,transform=ds.window_transform(w),invert=True)
 print('in county counts',np.unique(arr[m & (arr!=ds.nodata)],return_counts=True),'mask',m.sum())