import os, pandas as pd, numpy as np, rasterio, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(D+'/acs_pa.csv',dtype={'GEOID':str}); print(a.columns.tolist(),len(a)); print(a.dtypes.to_dict()); print(a[a.county.eq(27)].head().to_string(index=False)); print('count county27',sum(a.county.eq(27)),'GEOIDs',a[a.county.eq(27)].GEOID.head().tolist())
with rasterio.open(D+'/landcover_pa.tif') as r:
 x=r.read(1); vals,c=np.unique(x,return_counts=True); print('unique',list(zip(vals.tolist(),c.tolist()))); print('mask',r.mask_flag_enums)
g=gpd.read_file(D+'/tracts_pa.gpkg'); print('geo count county 027',sum((g.STATEFP=='42')&(g.COUNTYFP=='027'))); print(g[(g.STATEFP=='42')&(g.COUNTYFP=='027')][['GEOID','NAMELSAD','ALAND','AWATER']].head().to_string(index=False))