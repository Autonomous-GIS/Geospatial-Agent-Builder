import geopandas as gpd, rasterio, numpy as np, os
from pathlib import Path
from rasterio.windows import from_bounds
from rasterio.features import geometry_mask
root=Path(os.environ['AGENT_DATA_DIR']); counties=gpd.read_file(root/'counties.geojson')
sel=counties[(counties.STATEFP=='12') & counties.NAME.isin(['Miami-Dade','Broward','Palm Beach'])].copy()
with rasterio.open(root/'landcover_fl.tif') as src:
 sel=sel.to_crs(src.crs)
 for _,r in sel.iterrows():
  w=from_bounds(*r.geometry.bounds,transform=src.transform).round_offsets().round_lengths().intersection(rasterio.windows.Window(0,0,src.width,src.height))
  a=src.read(1,window=w); inside=geometry_mask([r.geometry.__geo_interface__],a.shape,src.window_transform(w),invert=True,all_touched=False)
  data=a[inside]; dev=np.isin(data,[21,22,23,24]);
  dev_n=int(dev.sum()); valid_n=int((data!=src.nodata).sum()); area_km2=dev_n*900/1e6
  land_km2=float(r.CENSUSAREA)*2.589988110336
  print(r.NAME,dev_n,area_km2,land_km2,100*area_km2/land_km2,'valid area',valid_n*.0009,'coverage ratio',valid_n*.0009/land_km2)
