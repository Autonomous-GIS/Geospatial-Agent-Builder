import os, numpy as np, rasterio, geopandas as gpd
from rasterio.mask import mask
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR']); rpath=p/'landcover_fl.tif'
g=gpd.read_file(p/'counties.geojson')
target=g[(g.STATEFP=='12') & g.NAME.isin(['Miami-Dade','Broward','Palm Beach'])].to_crs('EPSG:5070')
with rasterio.open(rpath) as ds:
 print('raster CRS projected',ds.crs.is_projected,'units',ds.crs.linear_units)
 for _, row in target.sort_values('NAME').iterrows():
  ar,tr=mask(ds,[row.geometry],crop=True,all_touched=False,filled=False,indexes=1)
  v=ar.compressed().astype('int64')
  vals,c=np.unique(v,return_counts=True); hist=dict(zip(vals.tolist(),c.tolist()))
  valid=len(v); water=hist.get(11,0); dev=sum(hist.get(x,0) for x in (21,22,23,24)); land=valid-water
  print(row.NAME, 'hist',hist,'valid',valid,'water',water,'land',land,'developed',dev,'share',dev/land if land else None,'land_km2',land*.0009,'dev_km2',dev*.0009,'census_km2',row.CENSUSAREA*2.589988110336)
