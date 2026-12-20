import os, geopandas as gpd, pandas as pd, rasterio
base=os.environ['AGENT_DATA_DIR']; p=gpd.read_file(base+'/H02_regional.gpkg');
cols=['huc8','huc12','name','hutype','humod','tohuc','areasqkm','noncontributingareasqkm']
print(p[cols].sort_values(['huc8','huc12'],na_position='last').to_string(index=False))
# identify geometry inters and nearest local units projected
pt=gpd.read_file(base+'/conestoga_outlet.gpkg'); print('POINT',pt.to_string(index=False));
for i,r in p.iterrows():
 if r.geometry.intersects(pt.geometry.iloc[0]): print('intersect idx',i,r[cols].to_dict(),'geom area',r.geometry.area)
# polygon cover count/containment by HUC categories; check HUC12 neighborhood around gauge
pp=p[p.huc12.notna()].copy().to_crs(5070); g=pt.to_crs(5070).geometry.iloc[0]; pp['distance_km']=pp.geometry.distance(g)/1000; pp['area_geom_km2']=pp.geometry.area/1e6
print('nearest units',pp.nsmallest(10,'distance_km')[cols+['distance_km','area_geom_km2']].to_string(index=False))
# region hull and units geometry; dem
with rasterio.open(base+'/H01_lancaster_dem.tif') as r:
 print('DEM CRS/bounds/res/size/nodata',r.crs,r.bounds,r.res,r.width,r.height,r.nodata)
 print('outlet in DEM bounds',r.bounds.left<=-76.27718<=r.bounds.right and r.bounds.bottom<=40.0501<=r.bounds.top)
