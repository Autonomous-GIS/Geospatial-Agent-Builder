import os, geopandas as gpd, rasterio, fiona
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); p=D/'H02_regional.gpkg'
g=gpd.read_file(p)
print('rows',len(g),'huc8 nonnull',g.huc8.notna().sum(),'huc12 nonnull',g.huc12.notna().sum())
print('hutype counts',g.hutype.value_counts(dropna=False).to_dict())
print('unique huc8')
print(g[g.huc8.notna()][['huc8','name','areasqkm','tohuc']].to_string(index=False))
pt=gpd.read_file(D/'conestoga_outlet.gpkg')
for i,r in g.iterrows():
 if r.geometry.covers(pt.geometry.iloc[0]): print('contains outlet:',r[['huc8','huc12','name','hutype','tohuc','areasqkm']].to_dict())
print('\nHUC12 within huc8 02050306:')
print(g[(g.huc12.str.startswith('02050306',na=False))][['huc12','name','tohuc','areasqkm','hutype','humod']].to_string(index=False))
with rasterio.open(D/'H01_lancaster_dem.tif') as ds:
 print('DEM',ds.crs,ds.bounds,ds.width,ds.height,ds.res,ds.nodata,ds.dtypes)
