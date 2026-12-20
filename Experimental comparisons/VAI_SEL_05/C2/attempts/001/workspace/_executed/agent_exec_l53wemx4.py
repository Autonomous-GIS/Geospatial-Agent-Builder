import pandas as pd, os, json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p)
print('shape',df.shape,'years',pd.to_datetime(df.date_local).dt.year.value_counts().sort_index().to_dict())
print('units',df.units.value_counts().to_dict(),'duration',df.sample_duration.value_counts().to_dict())
print('states',df.state_fips.value_counts().head().to_dict())
print('counties',df.groupby(['state_fips','county_fips']).size().sort_values(ascending=False).head(15).to_dict())
print('nulls',df.isna().sum().to_dict(),'neg', (df.pm25_daily_mean<0).sum(), 'zero',(df.pm25_daily_mean==0).sum())
print('dupe site date poc',df.duplicated(['state_fips','county_fips','site_num','poc','date_local']).sum())
print('dupe site date',df.duplicated(['state_fips','county_fips','site_num','date_local']).sum())
for county in [201,453]:
 d=df[(df.state_fips==48)&(df.county_fips==county)]
 print('\ncounty',county,'rows',len(d),'years',pd.to_datetime(d.date_local).dt.year.value_counts().sort_index().to_dict())
 print(d.groupby(['site_num','poc','latitude','longitude','units','sample_duration']).agg(n=('date_local','size'),first=('date_local','min'),last=('date_local','max'),days=('date_local','nunique'),mean=('pm25_daily_mean','mean')).to_string())
