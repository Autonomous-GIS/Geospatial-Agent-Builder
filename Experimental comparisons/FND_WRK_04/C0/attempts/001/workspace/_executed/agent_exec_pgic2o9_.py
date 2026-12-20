import pandas as pd,os
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'), parse_dates=['date_local'])
D['year']=D.date_local.dt.year
print(pd.crosstab([D.state_fips,D.year],D.sample_duration).to_string())
# site-poc duration count; site id includes state county site
for st in [42,53]:
 s=D[D.state_fips==st]
 print('\nstate',st,'sites',s[['county_fips','site_num']].drop_duplicates().shape[0])
 print(s.groupby(['sample_duration','poc']).size().to_string())
 print('rows same site date duration multiples:',s.groupby(['county_fips','site_num','date_local','sample_duration']).size().value_counts().to_dict())
