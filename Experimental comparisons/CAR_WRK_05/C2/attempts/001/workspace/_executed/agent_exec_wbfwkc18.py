import os,pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(os.path.join(D,'pm25_daily.csv')); d=df[(df.state_fips==53)&(df.county_fips==33)&(df.date_local.str.startswith('2024'))].copy()
print('rows',len(d),'duration',d.sample_duration.value_counts().to_dict(),'poc',d.poc.value_counts().to_dict())
print('sites',d.groupby(['site_num','latitude','longitude']).agg(rows=('pm25_daily_mean','size'), ndate=('date_local','nunique'), min_date=('date_local','min'),max_date=('date_local','max'),mean=('pm25_daily_mean','mean')).to_string())
print('per site-duration')
print(d.groupby(['site_num','sample_duration']).agg(rows=('pm25_daily_mean','size'),ndate=('date_local','nunique'),mean=('pm25_daily_mean','mean')).to_string())
print('repeat site date-poc count',d.duplicated(['site_num','poc','date_local']).sum())
g=gpd.read_file(os.path.join(D,'counties.geojson')); print(g[(g.STATEFP=='53') & (g.geometry.intersects(g[g.GEOID=='53033'].geometry.iloc[0].buffer(.5)))][['GEOID','NAME']].to_string(index=False))