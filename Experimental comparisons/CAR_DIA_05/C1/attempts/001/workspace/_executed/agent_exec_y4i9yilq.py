import geopandas as gpd,pandas as pd,numpy as np,os
p=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(p+'/counties.geojson');r=gpd.read_file(p+'/roads_wa.gpkg');pop=pd.read_csv(p+'/county_population.csv',dtype={'GEOID':str});
wa=c[c.STATEFP=='53'].copy(); rp=r.to_crs('EPSG:5070'); rp['length_km']=rp.geometry.length/1000; lengths=rp.groupby('county_geoid').length_km.sum();
wa['GEOID']=wa.GEOID.astype(str); wa=wa.merge(lengths.rename_axis('GEOID').reset_index(),on='GEOID',how='left');wa=wa.merge(pop[pop.state_name=='Washington'][['GEOID','population_2024']],on='GEOID',how='left');wa['km_per_1000']=wa.length_km/wa.population_2024*1000
for col in ['length_km','km_per_1000']:
 print('\n',col,'low');print(wa[['NAME',col]].sort_values(col).head(8).round(2).to_string(index=False));print('high');print(wa[['NAME',col]].sort_values(col,ascending=False).head(8).round(2).to_string(index=False))
print('overall road km',wa.length_km.sum(),'population',wa.population_2024.sum())
print('missing',wa[['length_km','population_2024']].isna().sum().to_dict())
print('correlation raw/pop',wa[['length_km','population_2024']].corr().iloc[0,1]);
