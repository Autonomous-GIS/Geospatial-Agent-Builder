import geopandas as gpd,pandas as pd,os
p=os.environ['AGENT_DATA_DIR']; roads=gpd.read_file(p+'/roads_wa.gpkg'); c=gpd.read_file(p+'/counties.geojson'); pop=pd.read_csv(p+'/county_population.csv')
roads['length_mi']=roads.to_crs('EPSG:32610').geometry.length/1609.344
s=roads.groupby('county_geoid').length_mi.sum()
wa=c[c.STATEFP=='53'][['GEOID','NAME','CENSUSAREA','geometry']].copy(); wa['road_mi']=wa.GEOID.map(s)
pop['GEOID']=pop.GEOID.astype(str).str.zfill(5); wa=wa.merge(pop[['GEOID','population_2024']],on='GEOID',how='left'); wa['per1000']=wa.road_mi/wa.population_2024*1000
print('missing',wa.isna().sum().to_dict())
print(wa[['NAME','road_mi','population_2024','per1000','CENSUSAREA']].sort_values('road_mi').head(10).round(2).to_string(index=False))
print('\ncap low'); print(wa[['NAME','road_mi','population_2024','per1000','CENSUSAREA']].sort_values('per1000').head(12).round(2).to_string(index=False))
print('\nhigh total'); print(wa.sort_values('road_mi',ascending=False)[['NAME','road_mi','per1000']].head(10).round(2).to_string(index=False))