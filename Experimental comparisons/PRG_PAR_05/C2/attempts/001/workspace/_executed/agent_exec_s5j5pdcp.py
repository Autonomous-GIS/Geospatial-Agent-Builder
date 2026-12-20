import geopandas as gpd, rasterio, numpy as np, os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(root/'tracts_wa.gpkg',layer='tracts')
k=g[(g.STATEFP=='53')&(g.COUNTYFP=='033')].to_crs('EPSG:5070')
print('king tracts',len(k),'bounds',k.total_bounds,'invalid',(~k.geometry.is_valid).sum(),'areas',k.geometry.area.min(),k.geometry.area.median())
with rasterio.open(root/'landcover_wa.tif') as ds:
 b=k.total_bounds
 win=rasterio.windows.from_bounds(*b,transform=ds.transform).round_offsets().round_lengths()
 print('win',win)
 a=ds.read(1,window=win,masked=True)
 vals,c=np.unique(a.compressed(),return_counts=True)
 print('classes',list(zip(vals.tolist(),c.tolist())))
 print('window transform',ds.window_transform(win))