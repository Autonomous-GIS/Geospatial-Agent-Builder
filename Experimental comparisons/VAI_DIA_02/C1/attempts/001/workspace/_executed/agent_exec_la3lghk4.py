import pandas as pd, os
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'))
p=D[D.state_fips.eq(42)]
g=p.groupby(['county_fips','site_num'])[['latitude','longitude']].agg(['nunique','min','max'])
print('coordinate-variable sites',((g.xs('nunique',axis=1,level=1)>1).any(axis=1)).sum())
# quality basics
print('negative', (p.pm25_daily_mean<0).sum(),'zero',(p.pm25_daily_mean==0).sum(),'null',p.pm25_daily_mean.isna().sum())
print('duration unique year rows', p.groupby(['year' if 'year' in p else 'sample_duration']).size().head())