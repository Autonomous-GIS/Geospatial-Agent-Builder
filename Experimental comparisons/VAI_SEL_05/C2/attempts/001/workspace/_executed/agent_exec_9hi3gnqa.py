import pandas as pd, os
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'))
x['date_local']=pd.to_datetime(x.date_local); x=x[(x.date_local.dt.year==2024)&(x.state_fips==48)&x.county_fips.isin([201,453])]
for dur in x.sample_duration.unique():
 d=x[x.sample_duration==dur]
 print('\n',dur)
 for c,g in d.groupby('county_fips'):
  print('county',c,'rows',len(g),'sites',g.site_num.nunique(),'sitepoc',g.groupby(['site_num','poc']).ngroups,'site-days',g.groupby(['site_num','date_local']).ngroups,'dates',g.date_local.nunique())
  print(g.groupby('site_num').agg(pocs=('poc','nunique'), rows=('poc','size'), dates=('date_local','nunique')).to_string())
# concurrent POC overlap per site/date duration
for dur in x.sample_duration.unique():
 d=x[x.sample_duration==dur]
 o=d.groupby(['county_fips','site_num','date_local']).agg(n=('poc','nunique'))
 print('overlap',dur,o[o.n>1].shape[0], 'of',len(o), 'max',o.n.max())