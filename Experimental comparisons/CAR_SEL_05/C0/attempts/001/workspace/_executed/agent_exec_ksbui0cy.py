import geopandas as gpd,pandas as pd,os
from pyproj import Geod
p=os.environ['AGENT_DATA_DIR']; r=gpd.read_file(p+'/roads_az.gpkg'); c=gpd.read_file(p+'/counties.geojson'); pop=pd.read_csv(p+'/county_population.csv')
road_codes=['S1100','S1200','S1400']; rr=r[r.MTFCC.isin(road_codes)].to_crs(5070); rr['len_mi']=rr.geometry.length/1609.344
s=rr.groupby('county_geoid').len_mi.sum().rename('road_miles'); c=c[c.STATEFP=='04'].merge(s,left_on='GEOID',right_index=True).merge(pop[['GEOID','population_2024']],on='GEOID'); c['rate']=c.road_miles/c.population_2024*1000
print(c[['NAME','road_miles','population_2024','rate']].sort_values('rate',ascending=False).to_string(index=False,float_format=lambda x:f'{x:,.2f}'))