# summarize bottom quintile overlap and raw/rate metric ranks
import geopandas as gpd,pandas as pd,os
p=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(p+'/counties.geojson'); r=gpd.read_file(p+'/roads_wa.gpkg'); pop=pd.read_csv(p+'/county_population.csv'); r['mi']=r.to_crs('EPSG:32610').length/1609.344; s=r.groupby('county_geoid').mi.sum(); pop.GEOID=pop.GEOID.astype(str).str.zfill(5)
x=c[c.STATEFP=='53'][['GEOID','NAME']].copy(); x['mi']=x.GEOID.map(s); x=x.merge(pop[['GEOID','population_2024']],on='GEOID'); x['rate']=x.mi*1000/x.population_2024
for col in ['mi','rate']:
 x[col+'_q']=pd.qcut(x[col],5,labels=False)+1
 print(col,'bottom 20%',x[x[col+'_q']==1].sort_values(col).NAME.tolist())
 print('top 20%',x[x[col+'_q']==5].sort_values(col).NAME.tolist())
print('median',x[['mi','rate']].median().to_dict())
