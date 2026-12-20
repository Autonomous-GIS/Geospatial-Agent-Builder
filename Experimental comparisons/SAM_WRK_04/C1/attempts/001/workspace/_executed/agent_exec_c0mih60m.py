import geopandas as gpd, rasterio, numpy as np, os
from rasterio.mask import mask
from rasterio.features import geometry_mask
from shapely.geometry import mapping
from shapely.ops import unary_union
D=os.environ['AGENT_DATA_DIR']; rr=rasterio.open(os.path.join(D,'landcover_pa.tif')); counties=gpd.read_file(os.path.join(D,'counties.geojson')); county=counties[counties.GEOID=='42027'].to_crs(rr.crs).geometry.iloc[0]
roads=gpd.read_file(os.path.join(D,'roads_pa.gpkg'),where="county_geoid='42027'"); print('crs',roads.crs); major=roads[roads.MTFCC.isin(['S1100','S1200'])].to_crs(rr.crs)
print('nroads',len(major),major.MTFCC.value_counts().to_dict())
arr,tr=mask(rr,[mapping(county)],crop=True,all_touched=False); land=arr[0];inside=(land!=rr.nodata)
area=unary_union(major.geometry.buffer(1000))
near=geometry_mask([mapping(area)],out_shape=land.shape,transform=tr,invert=True,all_touched=False) & inside
print('pixels',inside.sum(),'near',near.sum(),'valid values',np.unique(land[inside])); dev=np.isin(land,[21,22,23,24]);
for n,m in [('within 1km',near),('elsewhere',inside&~near)]: print(n,m.sum(),(dev&m).sum(),(dev&m).sum()/m.sum(), 'ha',(dev&m).sum()*0.09)
