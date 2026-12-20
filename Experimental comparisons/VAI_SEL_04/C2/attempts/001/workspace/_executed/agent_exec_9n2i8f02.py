import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); df=pd.read_csv(p)
x=df[(df.state_fips==42)&(df.county_fips==3)].copy(); x['year']=pd.to_datetime(x.date_local).dt.year
print('rows county',len(x),'years',x.year.value_counts().to_dict())
y=x[x.year==2024]
print('2024 rows',len(y),'site/poc', y.groupby(['site_num','poc']).agg(n=('date_local','size'),start=('date_local','min'),end=('date_local','max'),lat=('latitude','first'),lon=('longitude','first'),dur=('sample_duration','nunique')).to_string())
print('\nDuration by site')
print(y.groupby(['site_num','poc','sample_duration']).size().to_string())
print('\nduplicates keys date site poc',y.duplicated(['site_num','poc','date_local']).sum())
print('records',y.head().to_string(index=False))