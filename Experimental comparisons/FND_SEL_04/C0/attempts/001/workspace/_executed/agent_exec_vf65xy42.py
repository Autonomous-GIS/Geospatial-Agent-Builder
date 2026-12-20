import os, geopandas as gpd, pandas as pd, numpy as np, rasterio
from rasterio.mask import mask
from shapely.geometry import mapping
from pyproj import Transformer
from pyogrio import read_dataframe
root=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
c=gpd.read_file(root+'/counties.geojson'); c=c[c.STATEFP=='04'].copy().to_crs(5070); c['GEOID']=c.GEOID.astype(str)
pop=pd.read_csv(root+'/county_population.csv'); pop['GEOID']=pop.GEOID.astype(str).str.zfill(5)
# Read county-filtered roads and project / clip
allowed={'S1100','S1200','S1400','S1500','S1630','S1640','S1730','S1740','S1750','S1780'}
roadvals={}
for _,row in c.iterrows():
    g=read_dataframe(root+'/roads_az.gpkg', where=f"county_geoid = '{row.GEOID}'", columns=['MTFCC'], read_geometry=True)
    g=g[g.MTFCC.isin(allowed)].to_crs(5070)
    # intersection only within county
    geom=row.geometry
    lengths=g.geometry.intersection(geom).length.sum()
    roadvals[row.GEOID]=lengths/1000
print('road km range',min(roadvals.values()),max(roadvals.values()))
# Land cover developed acreage mask with county polygons
land={}
with rasterio.open(root+'/landcover_az.tif') as ds:
    print('raster crs',ds.crs)
    for _,row in c.iterrows():
        geom=row.geometry
        # county EPSG5070 == raster projection
        a,trans=mask(ds,[mapping(geom)],crop=True,filled=False)
        arr=a[0]
        valid=~arr.mask
        vals=arr.data
        dev=valid & np.isin(vals,[21,22,23,24])
        land[row.GEOID]=dev.sum()*900/1e6
    
res=c[['GEOID','NAME','geometry']].drop(columns='geometry').merge(pop[['GEOID','population_2024']],on='GEOID')
res['road_km']=res.GEOID.map(roadvals)
res['land_area_km2']=c.set_index('GEOID').geometry.area/1e6
res['developed_land_km2']=res.GEOID.map(land)
res['road_km_per_100_sq_km']=res.road_km/res.land_area_km2*100
res['road_km_per_1000_people']=res.road_km/res.population_2024*1000
res['road_km_per_sq_km_developed']=res.road_km/res.developed_land_km2
print(res.sort_values('road_km_per_100_sq_km')[['NAME','road_km','land_area_km2','developed_land_km2','population_2024','road_km_per_100_sq_km','road_km_per_1000_people','road_km_per_sq_km_developed']].to_string(index=False))