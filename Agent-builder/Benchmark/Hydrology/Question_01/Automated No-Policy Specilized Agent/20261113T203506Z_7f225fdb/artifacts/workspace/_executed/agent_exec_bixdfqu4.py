import geopandas as gpd,rasterio,os,datetime,json
D=os.environ['AGENT_DATA_DIR']
g=gpd.read_file(os.path.join(D,'H02_regional.gpkg'))
print('WBD loaddate values',g.loaddate.astype(str).value_counts().to_dict())
print('example epoch',datetime.datetime.fromtimestamp(1723803860000/1000,datetime.timezone.utc).isoformat())
print('area attrs min/max',g[g.huc12.notna()].areasqkm.min(),g[g.huc12.notna()].areasqkm.max())
with rasterio.open(os.path.join(D,'H01_lancaster_dem.tif')) as r:
 print('raster metadata',{'driver':r.driver,'crs':str(r.crs),'transform':str(r.transform),'nodata':r.nodata,'tags':r.tags(),'units':r.units,'dtype':r.dtypes,'res':r.res,'bounds':tuple(r.bounds)})
