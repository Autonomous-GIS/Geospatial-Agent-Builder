import rasterio, os, numpy as np, geopandas as gpd, fiona
p=os.path.join(os.environ['AGENT_DATA_DIR'],'landcover_az.tif'); r=rasterio.open(p)
print('shape',r.shape,'dtype',r.dtypes,'crs',r.crs,'bounds',r.bounds,'nodata',r.nodata,'res',r.res,'tags',r.tags())
a=r.read(1,masked=True); vals,c=np.unique(a.compressed(),return_counts=True); print('classes',list(zip(vals.tolist(),c.tolist()))[:100])
d=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')); print(d[['GEOID','NAME','CENSUSAREA']].to_string(index=False))
