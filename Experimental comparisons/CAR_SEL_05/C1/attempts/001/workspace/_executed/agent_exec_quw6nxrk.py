import geopandas as gpd, pandas as pd, pathlib, os, numpy as np
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); counties=gpd.read_file(D/'counties.geojson'); counties=counties[counties.STATEFP.eq('04')].copy(); counties['GEOID']=counties.GEOID.astype(str).str.zfill(5)
r=gpd.read_file(D/'roads_az.gpkg',engine='pyogrio')
# Project separate geometries to equal area, metres
rp=r.to_crs('EPSG:5070'); cp=counties.to_crs('EPSG:5070')
length=(rp.assign(length_m=rp.geometry.length).groupby('county_geoid').length_m.sum()/1609.344).rename('road_miles')
area=(cp.assign(area_sqmi=cp.geometry.area/(1609.344**2)).set_index('GEOID').area_sqmi).rename('area_sqmi_geom')
pop=pd.read_csv(D/'county_population.csv'); pop=pop[pop.state_fips.eq(4)].copy(); pop['GEOID']=pop.GEOID.astype(str).str.zfill(5)
out=pd.DataFrame({'GEOID':area.index}).set_index('GEOID').join(length).join(pop.set_index('GEOID').population_2024)
out['density']=out.road_miles/out.area_sqmi_geom
out['per_1000']=out.road_miles/out.population_2024*1000
out=out.join(counties.set_index('GEOID').NAME.rename('name'))
print(out.sort_values('density').to_string(float_format=lambda x:f'{x:,.2f}'))
print('\narea compare census sum',counties.CENSUSAREA.sum(),'geom',area.sum(),'diff%',(area.sum()/counties.CENSUSAREA.sum()-1)*100)
print('road total mi',length.sum(),'all county match',set(length.index)==set(counties.GEOID),'sum counts',len(r))
print('corr area vs road',r[['county_geoid']].head())
print('density vs per capita spearman',out[['density','per_1000']].corr(method='spearman').iloc[0,1], 'ranks')
print(out[['name','density','per_1000']].sort_values('per_1000').to_string(index=False))