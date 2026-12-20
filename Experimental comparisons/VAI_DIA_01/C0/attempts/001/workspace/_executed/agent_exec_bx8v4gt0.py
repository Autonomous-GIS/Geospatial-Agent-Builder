import geopandas as gpd, rasterio, rasterio.features, rasterio.windows, numpy as np, os
from rasterio.warp import transform_bounds
base=os.environ['AGENT_DATA_DIR']; county=gpd.read_file(base+'/counties.geojson'); k=county[(county.GEOID=='53033')].to_crs('EPSG:5070')
with rasterio.open(base+'/landcover_wa.tif') as src:
 geom=k.geometry.iloc[0]
 win=rasterio.windows.from_bounds(*geom.bounds, transform=src.transform).round_offsets().round_lengths()
 print('window',win, 'geom bounds',geom.bounds)
 arr=src.read(1,window=win)
 trans=src.window_transform(win)
 mask=rasterio.features.geometry_mask([geom],out_shape=arr.shape,transform=trans,invert=True,all_touched=False)
 values=arr[mask]; vals,c=np.unique(values,return_counts=True)
 print('pixels county',len(values),'counts',dict(zip(vals.tolist(),c.tolist())),'size',arr.shape)
