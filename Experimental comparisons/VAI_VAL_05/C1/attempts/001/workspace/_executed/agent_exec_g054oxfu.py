from pathlib import Path
import os, pandas as pd, json, rasterio, geopandas as gpd
D=Path(os.environ['AGENT_DATA_DIR'])
for f in ['pm25_daily.csv','acs_wa.csv']:
 df=pd.read_csv(D/f,nrows=5); print('\n',f,df.columns.tolist()); print(df.to_string(index=False))
print('\ntract layers')
g=gpd.list_layers(D/'tracts_wa.gpkg'); print(g)
for layer in g.name:
 x=gpd.read_file(D/'tracts_wa.gpkg',layer=layer,rows=2); print(layer,x.crs,x.columns.tolist()); print(x.drop(columns='geometry').to_string(index=False))
print('\ncounty')
x=gpd.read_file(D/'counties.geojson'); print(x.crs,x.columns.tolist()); print(x.head().drop(columns='geometry').to_string(index=False))
with rasterio.open(D/'landcover_wa.tif') as r: print('\nraster',r.crs,r.bounds,r.res,r.count,r.nodata,r.dtypes,r.width,r.height); print(r.tags())