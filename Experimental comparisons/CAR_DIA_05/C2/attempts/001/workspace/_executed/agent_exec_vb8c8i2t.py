import os
from pathlib import Path
import geopandas as gpd,pandas as pd,numpy as np
p=Path(os.environ['AGENT_DATA_DIR'])
wa=gpd.read_file(p/'counties.geojson'); wa=wa[wa.STATEFP=='53'].copy(); wa['GEOID']=wa.GEOID.astype(str).str.zfill(5)
r=gpd.read_file(p/'roads_wa.gpkg',layer='roads'); print('invalid road geoms',(~r.geometry.is_valid).sum(),'empty',r.geometry.is_empty.sum())
r['road_km']=r.to_crs('EPSG:5070').geometry.length/1000
agg=r.groupby('county_geoid').road_km.agg(['sum','count']).rename(columns={'sum':'road_km','count':'road_features'})
pop=pd.read_csv(p/'county_population.csv',dtype={'GEOID':str}); pop['GEOID']=pop.GEOID.str.zfill(5)
d=wa.merge(agg,left_on='GEOID',right_index=True,how='left').merge(pop[['GEOID','population_2024']],on='GEOID',how='left')
d['land_km2']=d.CENSUSAREA*2.58999
d['km_per_1000']=d.road_km/d.population_2024*1000
d['km_per_100_land_km2']=d.road_km/d.land_km2*100
d['rank_total']=d.road_km.rank(method='min').astype(int); d['rank_per_capita']=d.km_per_1000.rank(method='min').astype(int); d['rank_density']=d.km_per_100_land_km2.rank(method='min').astype(int)
d['rank_change_pc_minus_total']=d.rank_per_capita-d.rank_total
print('missing',d[['road_km','population_2024','land_km2']].isna().sum().to_dict(),'totals road km',d.road_km.sum(),'pop',d.population_2024.sum())
for key in ['rank_total','rank_per_capita','rank_density']:
 print('\nLOWEST',key); print(d.nsmallest(8,key)[['NAME','road_km','population_2024','km_per_1000','km_per_100_land_km2',key]].round(2).to_string(index=False))
 print('\nHIGHEST',key); print(d.nlargest(5,key)[['NAME','road_km','population_2024','km_per_1000','km_per_100_land_km2',key]].round(2).to_string(index=False))
print('\nLargest down ranks'); print(d.nsmallest(10,'rank_change_pc_minus_total')[['NAME','road_km','population_2024','km_per_1000','rank_total','rank_per_capita','rank_change_pc_minus_total']].to_string(index=False))
print('\nLargest up ranks'); print(d.nlargest(10,'rank_change_pc_minus_total')[['NAME','road_km','population_2024','km_per_1000','rank_total','rank_per_capita','rank_change_pc_minus_total']].to_string(index=False))
