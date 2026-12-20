import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p)
x=df[(df.state_fips==42)&(df.county_fips==3)].copy()
x['date_local']=pd.to_datetime(x.date_local, errors='coerce')
y=x[x.date_local.dt.year==2024]
print('rows',len(df),'county rows',len(x),'2024',len(y))
print('site keys',y.groupby(['site_num']).size().to_dict())
print('POCs',y.groupby(['site_num','poc']).size().to_string())
print('date range', y.date_local.min(), y.date_local.max(), 'units',y.units.unique(),'duration',y.sample_duration.unique())
print('duplicates key date per monitor',y.duplicated(['site_num','poc','date_local']).sum())
print(y.groupby('site_num').agg(pocs=('poc','nunique'),rows=('date_local','size'),days=('date_local','nunique'),lat=('latitude','first'),lon=('longitude','first')).to_string())