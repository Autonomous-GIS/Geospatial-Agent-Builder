import pandas as pd, os
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'))
a=D[(D.state_fips==42)&D.date_local.str.startswith('2024')]
print(a.groupby(['sample_duration','poc']).size().to_string())
# site date POC samples first duplicates
k=['county_fips','site_num','poc','date_local']
d=a[a.duplicated(k,keep=False)].sort_values(k)
print(d[k+['sample_duration','pm25_daily_mean','observation_count']].head(20).to_string(index=False))
print('pair diff by key duration')
piv=a.pivot_table(index=k,columns='sample_duration',values='pm25_daily_mean',aggfunc='first')
print(piv.notna().sum(axis=1).value_counts().to_dict())
print('exact pair',((piv['1 HOUR']-piv['24-HR BLK AVG']).abs()<1e-8).sum(),'median diff', (piv['1 HOUR']-piv['24-HR BLK AVG']).abs().median(),'max', (piv['1 HOUR']-piv['24-HR BLK AVG']).abs().max())
# site count pocs
print('pocs per site counts')
print(a.groupby(['county_fips','site_num']).poc.nunique().value_counts().to_dict())
