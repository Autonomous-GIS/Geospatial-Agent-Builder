import os, geopandas as gpd, pandas as pd, rasterio
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
for f in ['H02_regional.gpkg','conestoga_outlet.gpkg']:
 g=gpd.read_file(D/f); print('\n',f, g.crs,'n=',len(g));
 if 'H02' in f: print(g[['name','huc8','huc12','areasqkm','hutype','humod','tohuc','noncontributingareasqkm']].to_string(index=False));
 else: print(g[['site','reference']].to_string(index=False),g.geometry.iloc[0].wkt)
df=pd.read_csv(D/'conestoga_gauge_daily_2021.csv'); print('\nrows',len(df),'dates',df.datetime.min(),df.datetime.max(),'null',df.discharge_cfs.isna().sum()); print(df.discharge_cfs.describe(percentiles=[.5,.9,.95,.99])); print(df.nlargest(10,'discharge_cfs')[['datetime','discharge_cfs']].to_string(index=False));
with rasterio.open(D/'H01_lancaster_dem.tif') as r: print('dem',r.crs,r.bounds,r.res,r.shape,r.nodata)
