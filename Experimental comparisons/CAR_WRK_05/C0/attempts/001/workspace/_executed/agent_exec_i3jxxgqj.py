import os,json,pandas as pd,numpy as np,rasterio
from collections import Counter
root=os.environ['AGENT_DATA_DIR']
g=json.load(open(os.path.join(root,'counties.geojson'))); print(g.keys(),len(g['features'])); print(g['features'][0]['properties']);
wa=[f for f in g['features'] if str(f['properties'].get('STATEFP','')).zfill(2)=='53']; print('wa',len(wa),wa[0]['properties'])
df=pd.read_csv(os.path.join(root,'pm25_daily.csv')); d=df[pd.to_datetime(df.date_local).dt.year.eq(2024)]; print('2024',len(d)); print(d.groupby(['state_fips','county_fips']).size().sort_values(ascending=False).head(15)); king=d[(d.state_fips==53)&(d.county_fips==33)]; print('king',len(king),king.date_local.min(),king.date_local.max(),king.site_num.nunique(),king[['latitude','longitude']].drop_duplicates().shape); print(king.groupby(['site_num','poc','latitude','longitude']).agg(n=('pm25_daily_mean','count'),mean=('pm25_daily_mean','mean'),min=('pm25_daily_mean','min'),max=('pm25_daily_mean','max')).to_string())