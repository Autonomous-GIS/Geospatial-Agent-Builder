import os, geopandas as gpd, pandas as pd, rasterio
root=os.environ['AGENT_DATA_DIR']
print(pd.read_csv(root+'/acs_pa.csv',nrows=3).to_string())
print(pd.read_csv(root+'/acs_pa.csv').columns.tolist())
g=gpd.read_file(root+'/tracts_pa.gpkg'); print(g.shape,g.crs,g.columns.tolist()); print(g.head(2).to_string())
with rasterio.open(root+'/landcover_pa.tif') as r: print(r.profile); print(r.nodata)
