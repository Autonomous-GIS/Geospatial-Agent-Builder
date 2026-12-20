import geopandas as gpd, pandas as pd, pathlib, os
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(D/'counties.geojson'); c=c[c.STATEFP.eq('04')].copy(); c['GEOID']=c.GEOID.astype(str).str.zfill(5)
r=gpd.read_file(D/'roads_az.gpkg',engine='pyogrio')
cp=c.to_crs('EPSG:5070'); rp=r.to_crs('EPSG:5070')
length=rp.geometry.length.groupby(rp.county_geoid).sum()/1609.344; length.name='road_miles'
area=pd.Series(cp.geometry.area.values/(1609.344**2), index=cp.GEOID, name='area_sqmi_geom')
p=pd.read_csv(D/'county_population.csv'); p=p[p.state_fips.eq(4)].copy(); p['GEOID']=p.GEOID.astype(str).str.zfill(5); p=p.set_index('GEOID').population_2024
out=pd.concat([area,length,p],axis=1); out['density']=out.road_miles/out.area_sqmi_geom; out['per_1000']=out.road_miles/out.population_2024*1000
out=out.join(c.set_index('GEOID').NAME.rename('name'))
print(out.sort_values('density').to_string(float_format=lambda x:f'{x:,.2f}'))
print('area census',c.CENSUSAREA.sum(),'geom',area.sum(),'diff%',(area.sum()/c.CENSUSAREA.sum()-1)*100)
print('road total mi',length.sum(),'ids',set(length.index)==set(c.GEOID))
print('spearman',out[['density','per_1000']].corr(method='spearman').iloc[0,1])
print('rank per cap');print(out.sort_values('per_1000')[['name','density','per_1000']].to_string(index=False,float_format=lambda x:f'{x:.2f}'))