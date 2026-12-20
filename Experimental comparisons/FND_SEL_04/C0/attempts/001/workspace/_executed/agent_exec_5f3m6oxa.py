import os, geopandas as gpd, pandas as pd, numpy as np, rasterio
from rasterio.mask import mask
from shapely.geometry import mapping
from pyogrio import read_dataframe
from scipy.stats import spearmanr
root=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
c=gpd.read_file(root+'/counties.geojson'); c=c[c.STATEFP=='04'].copy().to_crs(5070); c.GEOID=c.GEOID.astype(str)
p=pd.read_csv(root+'/county_population.csv'); p.GEOID=p.GEOID.astype(str).str.zfill(5)
# Include road-like MTFCC categories, excluding pedestrian ways, stairs, and bike paths.
road_codes={'S1100','S1200','S1400','S1500','S1630','S1640','S1730','S1740','S1750','S1780'}
road_km={}; developed_km2={}
with rasterio.open(root+'/landcover_az.tif') as ds:
 for _,county in c.iterrows():
  g=read_dataframe(root+'/roads_az.gpkg',where=f"county_geoid = '{county.GEOID}'",columns=['MTFCC']).to_crs(5070)
  g=g[g.MTFCC.isin(road_codes)]
  road_km[county.GEOID]=g.geometry.intersection(county.geometry).length.sum()/1000
  a,_=mask(ds,[mapping(county.geometry)],crop=True,filled=False)
  arr=a[0]; valid=~arr.mask
  # NLCD-style class values 21-24 interpreted as developed; count pixel centers in county.
  developed_km2[county.GEOID]=int((valid & np.isin(arr.data,[21,22,23,24])).sum())*900/1e6
z=c[['GEOID','NAME']].merge(p[['GEOID','population_2024']],on='GEOID')
z['road_km']=z.GEOID.map(road_km)
z['county_land_area_km2']=z.GEOID.map(c.set_index('GEOID').geometry.area/1e6)
z['developed_land_km2']=z.GEOID.map(developed_km2)
z['developed_land_pct']=100*z.developed_land_km2/z.county_land_area_km2
z['road_km_per_100_sq_km_land']=100*z.road_km/z.county_land_area_km2
z['road_km_per_1000_people']=1000*z.road_km/z.population_2024
z['road_km_per_sq_km_developed_land']=z.road_km/z.developed_land_km2
metrics=['road_km_per_100_sq_km_land','road_km_per_1000_people','road_km_per_sq_km_developed_land']
for m in metrics: z[m+'_limited_rank']=z[m].rank(method='min',ascending=True).astype(int)
z=z.rename(columns={'GEOID':'county_geoid','NAME':'county_name'})
columns=['county_geoid','county_name','population_2024','county_land_area_km2','developed_land_km2','developed_land_pct','road_km','road_km_per_100_sq_km_land','road_km_per_1000_people','road_km_per_sq_km_developed_land']+[m+'_limited_rank' for m in metrics]
z[columns].sort_values('county_geoid').to_csv(out+'/county_indicators.csv',index=False,float_format='%.3f')
print('corr',[(metrics[i],metrics[j],round(spearmanr(z[metrics[i]+'_limited_rank'],z[metrics[j]+'_limited_rank']).statistic,2)) for i in range(3) for j in range(i+1,3)])
for m in metrics: print(m,', '.join(z.sort_values(m).head(5).county_name.tolist()))
print('files',os.path.getsize(out+'/county_indicators.csv'))