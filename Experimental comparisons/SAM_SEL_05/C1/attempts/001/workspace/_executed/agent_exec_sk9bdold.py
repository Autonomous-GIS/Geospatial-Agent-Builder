import os, pandas as pd, rasterio, json, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
p=os.path.join(D,'pm25_daily.csv')
df=pd.read_csv(p,nrows=5); print('csv columns',df.columns.tolist()); print(df.to_string(index=False)); print('shape',sum(1 for _ in open(p))-1)
with rasterio.open(os.path.join(D,'landcover_wa.tif')) as r: print('raster',r.crs,r.bounds,r.width,r.height,r.count,r.dtypes,r.nodata,r.transform); print('tags',r.tags()); print('band tags',r.tags(1))
g=gpd.read_file(os.path.join(D,'counties.geojson')); print(g.crs,g.columns.tolist(),g.head(2).to_string())