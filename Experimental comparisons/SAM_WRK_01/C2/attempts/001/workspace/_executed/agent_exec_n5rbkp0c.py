import os,numpy as np,pandas as pd,geopandas as gpd,rasterio
from rasterio.features import geometry_mask,geometry_window
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE']); o=pd.read_csv(ws/'tract_results.csv',dtype={'GEOID':str}); g=gpd.read_file(root/'tracts_pa.gpkg'); g['GEOID']=g.GEOID.astype(str); geom=g[g.GEOID=='42027010100'].to_crs(5070).geometry.iloc[0]
with rasterio.open(root/'landcover_pa.tif') as src:
 geom=g[g.GEOID=='42027010100'].to_crs(src.crs).geometry.iloc[0]; win=geometry_window(src,[geom.__geo_interface__]); arr=src.read(1,window=win,masked=True); trans=src.window_transform(win); inside=geometry_mask([geom.__geo_interface__],out_shape=arr.shape,transform=trans,invert=True,all_touched=False); vals=arr[inside & ~np.ma.getmaskarray(arr)]; print('n',len(vals),'developed',np.isin(vals,[21,22,23,24]).sum(),'water',np.sum(vals==11)); x=o[o.GEOID=='42027010100'].iloc[0]; print('record',x.valid_pixel_count,x.developed_pixel_count,x.water_pixel_count_assumed_code_11,x.developed_share_valid_land_pct)
