import pandas as pd,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv');d=pd.read_csv(p);d['date_local']=pd.to_datetime(d.date_local)
x=d[(d.state_fips==12)&d.county_fips.isin([11,86])&(d.date_local.dt.year==2024)&(d.sample_duration=='24-HR BLK AVG')].copy();x['county']=x.county_fips.map({11:'Broward',86:'Miami-Dade'})
sd=x.groupby(['county','site_num','date_local'],as_index=False).pm25_daily_mean.mean()
for label,z in [('all',sd),('exclude Jan1',sd[sd.date_local!='2024-01-01']),('exclude >50',sd[sd.pm25_daily_mean<=50])]:
 day=z.groupby(['county','date_local']).pm25_daily_mean.mean().unstack('county')
 print(label,'site-day mean',z.groupby('county').pm25_daily_mean.mean().to_dict(),'site equal',z.groupby(['county','site_num']).pm25_daily_mean.mean().groupby('county').mean().to_dict(),'daily paired',(day['Miami-Dade']-day['Broward']).mean(),'median',(day['Miami-Dade']-day['Broward']).median(),'pos',(day['Miami-Dade']>day['Broward']).sum(),'neg',(day['Miami-Dade']<day['Broward']).sum())
site=x.groupby(['county','site_num','date_local']).pm25_daily_mean.mean().groupby(['county','site_num']).mean()
print('\nLOO')
for c in ['Broward','Miami-Dade']:
 g=site[c];print(c,'full',g.mean(),'drop each',{int(i):float(g.drop(i).mean()) for i in g.index})
