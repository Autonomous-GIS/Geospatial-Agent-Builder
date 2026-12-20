import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p,dtype=str); d=d[d.state_fips.str.zfill(2)=='42'].copy()
for keys in [['county_fips','site_num','poc','date_local'],['county_fips','site_num','poc','date_local','sample_duration']]:
 groups=d.groupby(keys).size(); print(keys,'groups repeated',int((groups>1).sum()),'extra rows',int((groups-1).clip(lower=0).sum()),'max',int(groups.max()))
print('same site-poc-date with multiple durations')
g=d.groupby(['county_fips','site_num','poc','date_local']).sample_duration.nunique()
print(int((g>1).sum()))
print('rows',len(d),'all sites',d[['county_fips','site_num']].drop_duplicates().shape[0])