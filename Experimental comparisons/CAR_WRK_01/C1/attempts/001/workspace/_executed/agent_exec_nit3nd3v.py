import os, pandas as pd, geopandas as gpd, rasterio
D=os.environ['AGENT_DATA_DIR']
print(pd.read_csv(D+'/acs_pa.csv', nrows=5).to_string(index=False))
g=gpd.read_file(D+'/tracts_pa.gpkg'); print('\nGPKG',len(g),g.crs,g.geom_type.value_counts().to_dict(),g.columns.tolist()); print(g.head(3).drop(columns='geometry').to_string(index=False)); print(g.total_bounds)
with rasterio.open(D+'/landcover_pa.tif') as r: print('\nRASTER',r.count,r.crs,r.bounds,r.transform,r.width,r.height,r.dtypes,r.nodata,r.res); print(r.tags()); print(r.tags(1))