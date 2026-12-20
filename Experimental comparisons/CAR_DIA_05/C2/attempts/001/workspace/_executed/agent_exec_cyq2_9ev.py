# compact metrics needed for interpretation
import os
from pathlib import Path
import geopandas as gpd,pandas as pd
p=Path(os.environ['AGENT_DATA_DIR']); wa=gpd.read_file(p/'counties.geojson');wa=wa[wa.STATEFP=='53'];wa['GEOID']=wa.GEOID.astype(str).str.zfill(5)
r=gpd.read_file(p/'roads_wa.gpkg');r['road_km']=r.to_crs(5070).geometry.length/1000
x=r.groupby('county_geoid').road_km.sum().rename('road_km')
pop=pd.read_csv(p/'county_population.csv',dtype={'GEOID':str});pop.GEOID=pop.GEOID.str.zfill(5)
d=wa.merge(x,left_on='GEOID',right_index=True).merge(pop[['GEOID','population_2024']],on='GEOID');d['pc']=d.road_km/d.population_2024*1000;d['density']=d.road_km/(d.CENSUSAREA*2.58999)*100
d['rt']=d.road_km.rank(method='min').astype(int);d['rp']=d.pc.rank(method='min').astype(int);d['rd']=d.density.rank(method='min').astype(int)
d['delta']=d.rp-d.rt
print('rates total',round(d.road_km.sum()/d.population_2024.sum()*1000,2),'range PC',round(d.pc.min(),2),round(d.pc.max(),2),'range density',round(d.density.min(),2),round(d.density.max(),2))
for n in ['King','Clark','Pierce','Snohomish','Spokane','Yakima','Ferry','Garfield','Lincoln','Columbia','Skamania','Wahkiakum','San Juan','Jefferson','Whatcom','Island']:
 z=d[d.NAME==n].iloc[0];print(n, 'total-rank',z.rt,'pc-rank',z.rp,'delta',z.delta,'pc',round(z.pc,1),'density-rank',z.rd,'density',round(z.density,1))
print('lowest pc 10',', '.join(d.nsmallest(10,'pc').NAME.tolist()))
print('largest rank drops',d.nsmallest(8,'delta')[['NAME','rt','rp']].to_dict('records'))
print('largest rank rises',d.nlargest(8,'delta')[['NAME','rt','rp']].to_dict('records'))
print('linear ids dup frac',r.LINEARID.duplicated().mean(), 'unique',r.LINEARID.nunique(), 'features',len(r))
