import os, geopandas as gpd, pandas as pd, rasterio
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(D/'H02_regional.gpkg'); p=gpd.read_file(D/'conestoga_outlet.gpkg'); pt=p.geometry.iloc[0]
print('point',pt.wkt)
print('intersect units:')
for _,r in g.iterrows():
 if r.geometry.intersects(pt): print(r.get('name'),r.get('huc8'),r.get('huc12'),r.get('areasqkm'),r.get('hutype'),r.get('humod'))
print('near distances in deg')
print(g.assign(dist=g.distance(pt)).sort_values('dist')[['name','huc8','huc12','areasqkm','dist']].head(8).to_string(index=False))
df=pd.read_csv(D/'conestoga_gauge_daily_2021.csv'); print('rows/date',len(df),df.datetime.min(),df.datetime.max(),'missing',df.discharge_cfs.isna().sum()); print(df.discharge_cfs.describe(percentiles=[.5,.9,.95,.99]).to_string()); print(df.nlargest(10,'discharge_cfs')[['datetime','discharge_cfs']].to_string(index=False));
with rasterio.open(D/'H01_lancaster_dem.tif') as r: print('dem',r.crs,r.bounds,r.res,r.shape,r.nodata)
