import os, geopandas as gpd,pandas as pd,numpy as np,rasterio,rasterio.features,rasterio.windows
from shapely.geometry import mapping
b=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(b+'/counties.geojson'); c=c[c.STATEFP=='04'].copy().to_crs('EPSG:5070').sort_values('GEOID').reset_index(drop=True)
with rasterio.open(b+'/landcover_az.tif') as ds:
 win=rasterio.windows.from_bounds(*c.total_bounds, transform=ds.transform).round_offsets().round_lengths(); arr=ds.read(1,window=win); tr=ds.window_transform(win)
 lab=rasterio.features.rasterize([(mapping(g),i+1) for i,g in enumerate(c.geometry)],out_shape=arr.shape,transform=tr,fill=0,dtype='uint8',all_touched=False)
 vals=[]
 for i,row in c.iterrows():
  mask=lab==i+1; count=int(mask.sum()); valid=int(np.count_nonzero(mask & (arr!=0))); dev=int(np.count_nonzero(mask & np.isin(arr,[21,22,23,24])))
  vals.append((row.GEOID,count,valid,dev,valid*900/1e6,dev*900/1e6))
 lc=pd.DataFrame(vals,columns=['GEOID','county_pixels','valid_pixels','developed_pixels','raster_valid_km2','developed_land_km2'])
 print('raster window',arr.shape,arr.min(),arr.max()); print(lc.to_string(index=False))