# repeat minimal using prior context unavailable fresh run full calculations and area corrected then output ranks
import os, geopandas as gpd, pandas as pd, numpy as np, rasterio
from rasterio.mask import mask
from shapely.geometry import mapping
from pyogrio import read_dataframe
r=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(r+'/counties.geojson'); c=c[c.STATEFP=='04'].copy().to_crs(5070); c.GEOID=c.GEOID.astype(str)
p=pd.read_csv(r+'/county_population.csv'); p.GEOID=p.GEOID.astype(str).str.zfill(5)
allowed={'S1100','S1200','S1400','S1500','S1630','S1640','S1730','S1740','S1750','S1780'}
lengths={}; developed={}
with rasterio.open(r+'/landcover_az.tif') as ds:
 for _,x in c.iterrows():
  gg=read_dataframe(r+'/roads_az.gpkg',where=f"county_geoid = '{x.GEOID}'",columns=['MTFCC']).to_crs(5070)
  lengths[x.GEOID]=gg[gg.MTFCC.isin(allowed)].geometry.intersection(x.geometry).length.sum()/1000
  a,_=mask(ds,[mapping(x.geometry)],crop=True,filled=False); ar=a[0]
  developed[x.GEOID]=((~ar.mask)&np.isin(ar.data,[21,22,23,24])).sum()*0.0009
res=c[['GEOID','NAME']].merge(p[['GEOID','population_2024']],on='GEOID')
res['land_area_km2']=res.GEOID.map(c.set_index('GEOID').geometry.area/1e6)
res['road_km']=res.GEOID.map(lengths);res['developed_land_km2']=res.GEOID.map(developed)
res['road_km_per_100_sq_km']=res.road_km/res.land_area_km2*100
res['road_km_per_1000_people']=res.road_km/res.population_2024*1000
res['road_km_per_sq_km_developed']=res.road_km/res.developed_land_km2
for metric in ['road_km_per_100_sq_km','road_km_per_1000_people','road_km_per_sq_km_developed']:
 res[metric+'_limited_rank']=res[metric].rank(method='min',ascending=True).astype(int)
print(res.sort_values('road_km_per_100_sq_km').to_string(index=False))
print('areas',res.land_area_km2.sum())