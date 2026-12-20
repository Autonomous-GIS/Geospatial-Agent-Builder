import pandas as pd,os
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'),parse_dates=['date_local'])
q=D[D.sample_duration.isin(['24 HOUR','24-HR BLK AVG'])]
keys=['state_fips','county_fips','site_num','poc','date_local','sample_duration']
print('dup exact keys',q.duplicated(keys,keep=False).sum(),q.groupby(keys).size().value_counts().head().to_dict())
print('PA/WA counts by duration',q[q.state_fips.isin([42,53])].groupby(['state_fips','sample_duration']).agg(rows=('pm25_daily_mean','size'),pocs=('poc','nunique'),site=('site_num','nunique')))
print('site-year annual support:')
q['year']=q.date_local.dt.year
s=q[q.state_fips.isin([42,53])].groupby(['state_fips','county_fips','site_num','year']).agg(n=('pm25_daily_mean','size'),avg=('pm25_daily_mean','mean'),pocs=('poc','nunique'))
print(s.groupby(['state_fips','year']).agg(sites=('avg','size'),daily=('n','sum'),nmin=('n','min'),nmed=('n','median'),nmax=('n','max')).to_string())
