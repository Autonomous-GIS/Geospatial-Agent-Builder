import os, rasterio, geopandas as gpd, numpy as np, pandas as pd
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
p=base/'epa_2024_training_sites.gpkg'
print('layers',gpd.list_layers(p).to_string(index=False))
g=gpd.read_file(p)
print('sites',g.shape, 'crs',g.crs,'cols',g.columns.tolist())
print(g.head(8).to_string())
print('dtypes',g.dtypes.to_dict())
print('geometry types',g.geom_type.value_counts().to_dict(), 'bounds',g.total_bounds)
print('nulls',g.isna().sum().to_dict())
for f in ['epa_2024_idw_8_neighbors.tif','epa_2024_screening_candidate_b.tif']:
 with rasterio.open(base/f) as ds:
  a=ds.read(1,masked=True).astype('float64')
  print('\n',f, 'valid',a.count(),'min',float(a.min()),'p2/p25/med/p75/p98',np.percentile(a.compressed(),[2,25,50,75,98]),'max',float(a.max()),'mask fraction',np.ma.getmaskarray(a).mean())
  print('tags',ds.tags())