import pandas as pd, pathlib, os
D=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv')
for s in [42,53]:
 x=D[D.state_fips==s]
 print('\n',s, x.groupby('sample_duration').size().to_dict())
 print(x.groupby(['sample_duration','observation_count']).size().groupby(level=0).agg(['count','sum']).to_string())
 print('distinct key duration duplicates',x.duplicated(['state_fips','county_fips','site_num','poc','date_local']).sum())
 dup=x[x.duplicated(['state_fips','county_fips','site_num','poc','date_local'],keep=False)].sort_values(['site_num','poc','date_local'])
 print(dup.head(12)[['site_num','poc','date_local','pm25_daily_mean','sample_duration','observation_count']].to_string(index=False))
