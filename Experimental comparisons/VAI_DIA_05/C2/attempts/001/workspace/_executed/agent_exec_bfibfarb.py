import pandas as pd, numpy as np, os,json
from shapely.geometry import shape,Point
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p);d['date_local']=pd.to_datetime(d.date_local)
x=d[(d.state_fips==12)&d.county_fips.isin([11,86])&(d.date_local.dt.year==2024)&(d.sample_duration=='24-HR BLK AVG')].copy();x['county']=x.county_fips.map({11:'Broward',86:'Miami-Dade'})
for c,z in x.groupby('county'):
 print(c,'coords')
 print(z[['site_num','latitude','longitude']].drop_duplicates().to_string(index=False))
# daily county means with site daily mean; monthly
sd=x.groupby(['county','site_num','date_local'],as_index=False).pm25_daily_mean.mean()
day=sd.groupby(['county','date_local']).pm25_daily_mean.mean().unstack(0)
print('day cols',day.notna().sum(),'annual daily mean',day.mean().to_dict(),'diff', (day['Miami-Dade']-day['Broward']).mean(),'median diff',(day['Miami-Dade']-day['Broward']).median())
print('monthly')
print(pd.DataFrame({'M':day['Miami-Dade'].groupby(day.index.month).mean(),'B':day['Broward'].groupby(day.index.month).mean(),'diff':(day['Miami-Dade']-day['Broward']).groupby(day.index.month).mean(),'n':day['Miami-Dade'].groupby(day.index.month).count()}).to_string())
# extremes impacts trim top one county-site daily, top 1/5/10 values per county per-site? 
for c,z in sd.groupby('county'):
 print(c,'overall quantiles',z.pm25_daily_mean.quantile([.5,.9,.95,.99,.995,1]).to_dict(),'top rows',z.nlargest(5,'pm25_daily_mean')[['site_num','date_local','pm25_daily_mean']].to_dict('records'))
# geometry
with open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')) as f:g=json.load(f)
polys={ft['properties']['GEOID']:shape(ft['geometry']) for ft in g['features'] if ft['properties']['GEOID'] in ['12011','12086']}
print('polys',[(k,poly.is_valid,poly.geom_type) for k,poly in polys.items()])
for c,z in x.groupby('county'):
 geoid='12011' if c=='Broward' else '12086'
 sites=z[['site_num','latitude','longitude']].drop_duplicates()
 print(c,[(int(r.site_num),polys[geoid].covers(Point(r.longitude,r.latitude)),polys[geoid].distance(Point(r.longitude,r.latitude))) for r in sites.itertuples()])
