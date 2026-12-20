import os, geopandas as gpd,pandas as pd,rasterio,numpy as np
b=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(b+'/counties.geojson'); p=pd.read_csv(b+'/county_population.csv')
print('county rows',len(c),'AZ',sum(c.STATEFP=='04'),c.loc[c.STATEFP=='04',['GEOID','NAME','CENSUSAREA']].to_dict('records'))
print('pop shape cols',p.shape,p.columns.tolist()); print(p.head(15).to_string(index=False)); print('pop tail',p.tail(3).to_string(index=False))
with rasterio.open(b+'/landcover_az.tif') as d:
 print('raster metadata',d.crs,d.bounds,d.shape,d.count,d.dtypes,d.nodata,d.res); print('tags',d.tags()); a=d.read(1); u,n=np.unique(a,return_counts=True); print('values',list(zip(u[:100].tolist(),n[:100].tolist())))