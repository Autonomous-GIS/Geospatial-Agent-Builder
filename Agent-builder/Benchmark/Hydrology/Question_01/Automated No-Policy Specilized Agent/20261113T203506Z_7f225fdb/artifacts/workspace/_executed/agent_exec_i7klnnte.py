import geopandas as gpd,os,rasterio
from shapely.geometry import box
D=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(os.path.join(D,'H02_regional.gpkg')); h=g[g.huc12.notna()].copy();h['huc12']=h.huc12.astype(str);h['tohuc']=h.tohuc.astype('string')
target='020503061107'; us={target}
while 1:
 n=len(us);us|=set(h.loc[h.tohuc.isin(us),'huc12']);
 if len(us)==n:break
s=h[h.huc12.isin(us)].to_crs('EPSG:26918');
r=rasterio.open(os.path.join(D,'H01_lancaster_dem.tif')); rect=box(*r.bounds)
s['frac_dem']=s.geometry.intersection(rect).area/s.geometry.area
print('candidate area',s.geometry.area.sum()/1e6,'DEM-covered total fraction',s.geometry.intersection(rect).area.sum()/s.geometry.area.sum())
print(s[['huc12','name','frac_dem']].to_string(index=False))
print('candidate union to target intersection check',s.geometry.unary_union.area/1e6)