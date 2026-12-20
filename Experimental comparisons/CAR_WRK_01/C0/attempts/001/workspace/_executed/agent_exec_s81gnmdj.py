import pandas as pd, geopandas as gpd, rasterio, os
p=os.environ['AGENT_DATA_DIR']
print(pd.read_csv(p+'/acs_pa.csv',nrows=5).to_string())
g=gpd.read_file(p+'/tracts_pa.gpkg'); print(g.shape, g.crs, g.columns.tolist()); print(g.head(2).to_string())
with rasterio.open(p+'/landcover_pa.tif') as r: print(r.crs,r.bounds,r.res,r.count,r.dtypes,r.nodata,r.width,r.height); print(r.tags())