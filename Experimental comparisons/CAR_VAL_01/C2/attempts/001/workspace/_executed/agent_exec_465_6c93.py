import os, geopandas as gpd, rasterio, numpy as np
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(root/'counties.geojson')
print('counties',len(c),'crs',c.crs,'columns',c.columns.tolist(),'types',c.geom_type.value_counts().to_dict(),'bounds',c.total_bounds)
print(c.drop(columns='geometry').head(4).to_string(index=False))
print('target matches', c[c.astype(str).apply(lambda x:x.str.contains('King',case=False).any(),axis=1)].drop(columns='geometry').to_string(index=False))
with rasterio.open(root/'landcover_wa.tif') as ds:
 a=ds.read(1,masked=True)
 print('raster',ds.width,ds.height,ds.crs,ds.bounds,'nodata',ds.nodata,'masked count',np.ma.count_masked(a))
 vals,cnt=np.unique(a.compressed(),return_counts=True)
 print('values/counts',list(zip(vals.tolist(),cnt.tolist())))
 print('units',ds.units,'scales',ds.scales,'offsets',ds.offsets)
