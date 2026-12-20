import os, json
from pathlib import Path
import geopandas as gpd, pandas as pd, rasterio, numpy as np
D=Path(os.environ['AGENT_DATA_DIR'])
# county geo schema and King
c=gpd.read_file(D/'counties.geojson')
print('counties',len(c),c.crs,c.columns.tolist())
print(c[c.astype(str).apply(lambda x:x.str.contains('King',case=False).any(),axis=1)].drop(columns='geometry').to_string(index=False)[:3000])
with rasterio.open(D/'landcover_wa.tif') as r:
 print('raster',r.crs, r.bounds, r.res, r.width,r.height,r.count,r.dtypes,r.nodata)
 print('tags',r.tags()); print('bandtags',r.tags(1)); a=r.read(1,masked=True); vals,cnts=np.unique(a.compressed(),return_counts=True); print('values',list(zip(vals.tolist(),cnts.tolist()))[:100], 'nunique',len(vals))
# GPKG total and king
tract=gpd.read_file(D/'tracts_wa.gpkg')
print('tracts',len(tract),tract.crs)
print(tract[['STATEFP','COUNTYFP','GEOID','NAME']].query("STATEFP=='53' and COUNTYFP=='033'").head().to_string(index=False))
