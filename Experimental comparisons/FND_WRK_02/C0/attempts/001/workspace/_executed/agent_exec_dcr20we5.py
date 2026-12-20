import os, pandas as pd, geopandas as gpd, rasterio
D=os.environ['AGENT_DATA_DIR']
p=os.path.join(D,'acs_pa.csv')
df=pd.read_csv(p,nrows=5)
print(df.columns.tolist()); print(df.to_string(index=False))
g=gpd.read_file(os.path.join(D,'tracts_pa.gpkg'))
print('tracts',g.shape,g.crs,g.columns.tolist()); print(g.head(2).drop(columns='geometry').to_string(index=False))
with rasterio.open(os.path.join(D,'landcover_pa.tif')) as r:
 print(r.profile); print('bounds',r.bounds,'nodata',r.nodata)
