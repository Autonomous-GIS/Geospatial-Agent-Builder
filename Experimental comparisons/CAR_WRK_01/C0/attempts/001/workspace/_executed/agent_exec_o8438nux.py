import rasterio,numpy as np, pandas as pd, geopandas as gpd, os
p=os.environ['AGENT_DATA_DIR']
print(pd.read_csv(p+'/acs_pa.csv').query('county==27').head(30).to_string(index=False))
g=gpd.read_file(p+'/tracts_pa.gpkg'); x=g[(g.STATEFP=='42')&(g.COUNTYFP=='027')];print('county tracts',len(x),x[['GEOID','NAME','ALAND','AWATER']].head().to_string(index=False))
with rasterio.open(p+'/landcover_pa.tif') as r:
 a=r.read(1); vals,c=np.unique(a,return_counts=True); print('raster',r.crs,r.bounds,r.res,r.nodata, list(zip(vals.tolist(),c.tolist()))[:100]);print(r.tags(1))