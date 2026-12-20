import rasterio, numpy as np, os, geopandas as gpd
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
with rasterio.open(base/'landcover_az.tif') as d:
 a=d.read(1)
 vals,counts=np.unique(a,return_counts=True)
 print(list(zip(vals.tolist(),counts.tolist())))
g=gpd.read_file(base/'tracts_az.gpkg')
m=g[(g.STATEFP=='04')&(g.COUNTYFP=='013')]
print('Maricopa tracts',len(m),'bounds',m.total_bounds,'crs',g.crs,'areas min max',m.to_crs(5070).area.min(),m.to_crs(5070).area.max())