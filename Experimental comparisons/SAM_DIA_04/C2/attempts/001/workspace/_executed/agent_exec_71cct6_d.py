import os, rasterio, numpy as np, geopandas as gpd
from pathlib import Path
from collections import Counter
p=Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(p/'tracts_az.gpkg',layer='tracts')
print('tract count',len(g),'counties',g.groupby(['STATEFP','COUNTYFP']).size().to_dict())
c=g[(g.STATEFP=='04')&(g.COUNTYFP=='005')]
print('Coconino tracts',len(c),'geoid examples',c.GEOID.head().tolist(),'areas m2',c.to_crs(5070).area.sum(),'valid geometry',c.is_valid.all())
with rasterio.open(p/'landcover_az.tif') as r:
 a=r.read(1,masked=True)
 print('mask valid',int(a.count()),'value range',a.min(),a.max())
 print('hist',dict(zip(*np.unique(a.compressed(),return_counts=True))))
 print('tags',r.profile)
 print('Coco bounds',c.to_crs(5070).total_bounds)
