import os, geopandas as gpd, pandas as pd, rasterio
b=os.environ['AGENT_DATA_DIR']
r=gpd.read_file(b+'/roads_az.gpkg'); c=gpd.read_file(b+'/counties.geojson'); p=pd.read_csv(b+'/county_population.csv')
print('roads',len(r),r.crs,list(r.columns),r.geom_type.value_counts().to_dict()); print(r.head(3).to_string())
print('counties',len(c),c.crs,list(c.columns),c.head(3).to_string()); print('population',p.shape,p.columns.tolist(),p.head(10).to_string())
with rasterio.open(b+'/landcover_az.tif') as ds: print('raster',ds.crs,ds.bounds,ds.shape,ds.count,ds.dtypes,ds.nodata,ds.res,ds.tags())