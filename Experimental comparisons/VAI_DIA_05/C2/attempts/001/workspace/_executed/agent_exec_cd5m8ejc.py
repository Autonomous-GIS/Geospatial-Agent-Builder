import os,pandas as pd,numpy as np
D=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv');d=pd.read_csv(D);d['date_local']=pd.to_datetime(d.date_local)
d=d[(d.state_fips==12)&d.county_fips.isin([11,86])&(d.date_local.dt.year==2024)].copy();d['county']=d.county_fips.map({11:'Broward',86:'Miami-Dade'})
def calc(q):
 q=q.groupby(['county','site_num','date_local'],as_index=False).pm25_daily_mean.mean()
 day=q.groupby(['county','date_local']).pm25_daily_mean.mean().unstack(0)
 s=q.groupby(['county','site_num']).pm25_daily_mean.mean().groupby('county').mean()
 return q.groupby('county').pm25_daily_mean.mean(),s,day
for name,q in [('1h',d[d.sample_duration=='1 HOUR']),('mixed24',d[d.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])]),('poc3',d[(d.sample_duration=='24-HR BLK AVG')&(d.poc==3)]),('block_nojan',d[(d.sample_duration=='24-HR BLK AVG')&(d.date_local!='2024-01-01')])]:
 smean,sites,day=calc(q);print(name,'site-day diff',smean['Miami-Dade']-smean['Broward'],'equal diff',sites['Miami-Dade']-sites['Broward'],'sites',q.site_num.nunique(),q[q.county=='Miami-Dade'].site_num.nunique())
# LOO across site means primary
q=d[d.sample_duration=='24-HR BLK AVG'].groupby(['county','site_num','date_local'],as_index=False).pm25_daily_mean.mean()
ss=q.groupby(['county','site_num']).pm25_daily_mean.mean(); m=ss.groupby('county').mean()
out=[]
for c in ['Broward','Miami-Dade']:
 for site in ss.loc[c].index:
  v=ss.loc[c].drop(index=site).mean() if c=='Broward' else m['Broward']
  w=m['Miami-Dade'] if c=='Broward' else ss.loc[c].drop(index=site).mean()
  out.append(w-v)
print('loo range',min(out),max(out))
print('months positive',sum((lambda x:x['Miami-Dade'].mean()-x['Broward'].mean()>0)(day) for _,day in []))
# monthly primary daily county means
x=d[d.sample_duration=='24-HR BLK AVG'].groupby(['county','site_num','date_local'],as_index=False).pm25_daily_mean.mean().groupby(['county','date_local']).pm25_daily_mean.mean().unstack(0)
print('monthly signs',[(i,round((g['Miami-Dade']-g['Broward']).mean(),3)) for i,g in x.groupby(x.index.month)])