import os,json,collections
D=os.environ['AGENT_DATA_DIR']; g=json.load(open(os.path.join(D,'counties.geojson')))
for ft in g['features']:
 p=ft['properties']
 if p.get('NAME')=='King' and p.get('STATEFP')=='53': print(p,ft['geometry']['type'])
print(collections.Counter((ft['properties'].get('STATEFP'),ft['properties'].get('NAME')) for ft in g['features'] if ft['properties'].get('STATEFP')=='53').most_common(3))
import pandas as pd
x=pd.read_csv(os.path.join(D,'pm25_daily.csv'))
x['date_local']=pd.to_datetime(x.date_local)
y=x[(x.date_local.dt.year==2024)&(x.state_fips==53)&(x.county_fips==33)]
print('rows',len(y),'sites',y.site_num.nunique(),'poc',y.groupby(['site_num','poc']).size().to_dict())
print(y.groupby(['site_num','latitude','longitude']).agg(n=('pm25_daily_mean','size'),days=('date_local','nunique'),min=('date_local','min'),max=('date_local','max'),mean=('pm25_daily_mean','mean')).to_string())
