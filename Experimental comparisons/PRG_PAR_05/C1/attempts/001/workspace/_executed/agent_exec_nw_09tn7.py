import rasterio, numpy as np, geopandas as gpd, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); r=rasterio.open(D/'landcover_wa.tif')
a=r.read(1); u,c=np.unique(a,return_counts=True); print('values',list(zip(u.tolist(),c.tolist())))
g=gpd.read_file(D/'tracts_wa.gpkg'); king=g[(g.STATEFP=='53')&(g.COUNTYFP=='033')]; print('tracts total',len(g),'king',len(king),'crs',g.crs,'bounds',king.total_bounds)
print('gdf unique county',g[g.STATEFP=='53'].COUNTYFP.value_counts().head(10).to_dict())
