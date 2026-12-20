import os,pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p); pa=d[d.state_fips==42].copy()
ld=['state_fips','county_fips','site_num','date_local']
g=pa.groupby(ld)
size=g.size(); n_poc=g.poc.nunique()
print('groups',len(size),'multi rows',int((size>1).sum()),'single',int((size==1).sum()),'multi pocs',int((n_poc>1).sum()),'one poc',int((n_poc==1).sum()))
print('site pocs',pa.groupby(['state_fips','county_fips','site_num']).poc.nunique().sum())
print('PA row count by year',pa.date_local.str[:4].value_counts().sort_index().to_dict())
print('duration PA locdays',pa.groupby('sample_duration').apply(lambda x:x[ld].drop_duplicates().shape[0]).to_dict())
print('poc counts unique',pa.poc.nunique(),'max poc site',pa.groupby(['state_fips','county_fips','site_num']).poc.nunique().max())
print('key omissions dup pattern only')
q=pa.groupby(['state_fips','county_fips','site_num','poc','date_local']).sample_duration.agg(list)
print(pd.Series(['|'.join(sorted(x)) for x in q if len(x)>1]).value_counts().to_dict())