import os, pandas as pd, rasterio, json, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
p=os.path.join(D,'pm25_daily.csv')
df=pd.read_csv(p,nrows=5); print(df.to_string(index=False)); print(pd.read_csv(p,nrows=0).columns.tolist())
g=gpd.read_file(os.path.join(D,'counties.geojson')); print(g.crs, g.columns.tolist(), len(g)); print(g.head(3).to_string())
r=rasterio.open(os.path.join(D,'landcover_wa.tif')); print('raster',r.crs,r.bounds,r.width,r.height,r.count,r.dtypes,r.nodata); print('transform',r.transform); print('tags',r.tags()); print('band tags',r.tags(1))