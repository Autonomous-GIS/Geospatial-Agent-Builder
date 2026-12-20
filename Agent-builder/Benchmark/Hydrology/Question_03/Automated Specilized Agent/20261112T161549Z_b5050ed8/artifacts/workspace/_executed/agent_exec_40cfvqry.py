import os, geopandas as gpd, rasterio
from pyproj import Transformer
base=os.environ['AGENT_DATA_DIR']; p=gpd.read_file(base+'/H02_regional.gpkg'); pt=gpd.read_file(base+'/conestoga_outlet.gpkg')
cols=['huc8','huc12','name','hutype','humod','tohuc','areasqkm']
print('huc12 count',p.huc12.notna().sum(),'huc8 count',p.huc8.notna().sum())
print('intersect HUCs',p[p.geometry.intersects(pt.geometry.iloc[0])][cols].to_dict('records'))
pp=p[p.huc12.notna()].copy().to_crs(5070); pp['dist_km']=pp.geometry.distance(pt.to_crs(5070).geometry.iloc[0])/1000
print('nearest HUC12',pp.nsmallest(6,'dist_km')[cols+['dist_km']].to_string(index=False))
print('direct upstream tohuc to 061107',p[p.tohuc=='020503061107'][cols].to_string(index=False))
print('huc12 061107',p[p.huc12=='020503061107'][cols].to_dict('records'))
print('names huc8 summary',p.groupby('huc8',dropna=False).agg(n=('objectid','size'),area=('areasqkm','sum')).to_string())
with rasterio.open(base+'/H01_lancaster_dem.tif') as r:
 x,y=Transformer.from_crs('EPSG:4326',r.crs,always_xy=True).transform(-76.27718,40.0501)
 print('DEM',r.crs,r.bounds,r.res,r.width,r.height,r.nodata,'point XY',x,y,'inside',r.bounds.left<=x<=r.bounds.right and r.bounds.bottom<=y<=r.bounds.top)
