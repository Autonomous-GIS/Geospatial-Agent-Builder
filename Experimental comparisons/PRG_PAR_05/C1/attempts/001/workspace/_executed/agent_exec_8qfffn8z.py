import os,geopandas as gpd,pandas as pd,numpy as np,rasterio
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
g=gpd.read_file(D/'tracts_wa.gpkg'); k=g[(g.STATEFP.astype(str)=='53')&(g.COUNTYFP.astype(str)=='033')]
r=rasterio.open(D/'landcover_wa.tif'); kp=k.to_crs(r.crs)
print('selected',len(k),'unique geoid',k.GEOID.nunique(),'nullgeom',k.geometry.isna().sum(),'empty',k.geometry.is_empty.sum(),'invalid',(~k.geometry.is_valid).sum())
print('overlap raster bounds',int(kp.geometry.intersects(__import__('shapely').geometry.box(*r.bounds)).sum()),'of',len(kp))
df=pd.read_csv(W/'results.csv'); print('rows',len(df),'unique geoid',df.GEOID.nunique(),'share range center',df.center_developed_share_pct.min(),df.center_developed_share_pct.max(),'all',df.all_touched_developed_share_pct.min(),df.all_touched_developed_share_pct.max(),'alltouch>=center',bool((df.all_touched_valid_cells>=df.center_valid_cells).all()))
