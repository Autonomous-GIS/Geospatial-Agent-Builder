import os,geopandas as gpd,pandas as pd,numpy as np
b=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(b+'/counties.geojson'); c=c[c.STATEFP=='04'].copy(); c['GEOID']=c.GEOID.astype(str)
p=pd.read_csv(b+'/county_population.csv',dtype={'GEOID':str}); p=p[p.state_fips==4].copy(); p['GEOID']=p.GEOID.str.zfill(5)
# Recompute previously derived road length quickly from saved? in fresh process redo read and clip
roads=gpd.read_file(b+'/roads_az.gpkg'); roads['wkb']=roads.geometry.to_wkb(); roads=roads.drop_duplicates(['county_geoid','wkb']).drop(columns='wkb').to_crs('EPSG:5070')
cmet=c.to_crs('EPSG:5070'); vals=[]
for _,co in cmet.iterrows():
 x=roads[roads.county_geoid==co.GEOID].copy(); x=gpd.clip(x,co.geometry); x=x[x.MTFCC.isin({'S1100','S1200','S1400','S1500','S1630','S1640','S1730','S1740','S1750','S1780'})]; vals.append((co.GEOID,x.geometry.length.sum()/1000))
r=pd.DataFrame(vals,columns=['GEOID','road_km'])
# raster developed km2
import rasterio,rasterio.features,rasterio.windows
from shapely.geometry import mapping
with rasterio.open(b+'/landcover_az.tif') as ds:
 win=rasterio.windows.from_bounds(*cmet.total_bounds,transform=ds.transform).round_offsets().round_lengths(); a=ds.read(1,window=win); t=ds.window_transform(win)
 labels=rasterio.features.rasterize([(mapping(g),i+1) for i,g in enumerate(cmet.geometry)],out_shape=a.shape,transform=t,fill=0,dtype='uint8')
 dev=[]
 for i,g in enumerate(cmet.geometry): dev.append((cmet.iloc[i].GEOID,np.count_nonzero((labels==i+1)&np.isin(a,[21,22,23,24]))*900/1e6))
d=pd.DataFrame(dev,columns=['GEOID','developed_land_km2'])
df=c[['GEOID','NAME','CENSUSAREA']].merge(p[['GEOID','population_2024']],on='GEOID').merge(r,on='GEOID').merge(d,on='GEOID')
df['land_area_km2']=df.CENSUSAREA*2.589988110336
df['road_km_per_1000_people']=df.road_km/df.population_2024*1000
df['road_km_per_km2_land']=df.road_km/df.land_area_km2
df['road_km_per_km2_developed']=df.road_km/df.developed_land_km2
metrics=['road_km_per_1000_people','road_km_per_km2_land','road_km_per_km2_developed']
for m in metrics: df[m+'_rank_low']=df[m].rank(method='min').astype(int)
print(df.sort_values('NAME')[['NAME','road_km','land_area_km2','developed_land_km2','population_2024']+metrics+[x+'_rank_low' for x in metrics]].round(3).to_string(index=False))
print('\nBottom four each')
for m in metrics: print(m,df.nsmallest(4,m)[['NAME',m]].round(4).values.tolist())
print('correlations')
print(df[metrics].corr(method='spearman').round(3).to_string()); print('rank diffs')
print(df[['NAME']+[x+'_rank_low' for x in metrics]].sort_values('road_km_per_1000_people_rank_low').to_string(index=False))