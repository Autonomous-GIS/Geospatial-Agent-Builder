import os,pandas as pd,numpy as np
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']);out=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(base/'pm25_daily.csv');df['date']=pd.to_datetime(df.date_local,errors='coerce');df['year']=df.date.dt.year
df=df[df.state_fips.isin([42,53]) & df.year.isin([2023,2024]) & df.pm25_daily_mean.notna()].copy(); states={42:'Pennsylvania',53:'Washington'}; keys=['state_fips','county_fips','site_num']
hr=df[df.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])].copy();hr['priority']=hr.sample_duration.map({'24-HR BLK AVG':0,'24 HOUR':1});hr=hr.sort_values('priority').drop_duplicates(keys+['poc','date'])
daily=hr.groupby(keys+['date','year'],as_index=False).pm25_daily_mean.mean();daily['month']=daily.date.dt.month
siteyr=daily.groupby(keys+['year']).agg(site_mean=('pm25_daily_mean','mean'),n_days=('date','nunique')).reset_index();siteyr['coverage']=siteyr.n_days/siteyr.year.map({2023:365,2024:366});siteyr['eligible']=siteyr.coverage>=.75
cov=siteyr.pivot(index=keys,columns='year',values='coverage'); eligible_common=cov.index[(cov[2023]>=.75)&(cov[2024]>=.75)]
wide=siteyr.pivot(index=keys,columns='year',values='site_mean'); common=wide.dropna(subset=[2023,2024]).index
rows=[]
def add(method,s,mean23,mean24,n23,n24,npair,ncount=None,interpretation=''):
 rows.append(dict(method=method,state=states[s],mean_2023_ug_m3=mean23,mean_2024_ug_m3=mean24,change_2024_minus_2023_ug_m3=mean24-mean23,percent_change=(mean24/mean23-1)*100,n_monitors_2023=n23,n_monitors_2024=n24,n_monitors_paired=npair,interpretation=interpretation))
for method, predicate, text in [
('Primary: paired monitors, >=75% annual daily coverage',lambda x:x.index.isin(eligible_common),'Equal-weight monitor annual means; same eligible monitor set both years.'),
('Sensitivity: all eligible monitors, year-specific network',lambda x:x.eligible,'Equal-weight eligible monitor means; eligible sites may differ by year.'),
('Sensitivity: paired monitors, any nonzero annual coverage',lambda x:x.index.isin(common),'Equal-weight monitor means; no completeness threshold.')]:
 x=siteyr.set_index(keys); x=x[predicate(x)].reset_index()
 for s in states:
  p=x[x.state_fips.eq(s)]; a=p.groupby('year')['site_mean'].mean(); pair=p.groupby(keys).year.nunique().eq(2).sum()
  add(method,s,a.loc[2023],a.loc[2024],(p.year==2023).sum(),(p.year==2024).sum(),pair,interpretation=text)
# pooled daily values for primary paired set
for s in states:
 ids=[i for i in eligible_common if i[0]==s]; p=daily.set_index(keys); p=p[p.index.isin(ids)].reset_index(); a=p.groupby('year').pm25_daily_mean.mean()
 add('Sensitivity: pooled daily values at primary monitor set',s,a.loc[2023],a.loc[2024],p[p.year.eq(2023)][keys].drop_duplicates().shape[0],p[p.year.eq(2024)][keys].drop_duplicates().shape[0],len(ids),interpretation='Pooled daily values; monitors with more observed days get more weight.')
# Separate one-hour-derived daily summaries
h1=df[df.sample_duration.eq('1 HOUR')].groupby(keys+['date','year'],as_index=False).pm25_daily_mean.mean()
h1s=h1.groupby(keys+['year']).agg(site_mean=('pm25_daily_mean','mean'),n_days=('date','nunique')).reset_index();h1s['coverage']=h1s.n_days/h1s.year.map({2023:365,2024:366});hcov=h1s.pivot(index=keys,columns='year',values='coverage');he=hcov.index[(hcov[2023]>=.75)&(hcov[2024]>=.75)]
for s in states:
 p=h1s.set_index(keys);p=p[p.index.isin(he)].reset_index();p=p[(p.state_fips==s)&p.coverage.ge(.75)];a=p.groupby('year').site_mean.mean();pair=p.groupby(keys).year.nunique().eq(2).sum()
 add('Sensitivity: 1-hour-derived daily summaries, paired >=75%',s,a.loc[2023],a.loc[2024],(p.year==2023).sum(),(p.year==2024).sum(),pair,interpretation='Separate duration family, not blended with 24-hour summaries.')
# county pop-weighted common county sensitivity
pop=pd.read_csv(base/'county_population.csv');pop.state_fips=pop.state_fips.astype(int);pop.county_fips=pop.county_fips.astype(int)
ct=siteyr[siteyr.eligible].groupby(['state_fips','county_fips','year']).site_mean.mean().reset_index();ctw=ct.pivot(index=['state_fips','county_fips'],columns='year',values='site_mean').dropna()
for s in states:
 cids=ctw.loc[s].index.tolist();c=ct[(ct.state_fips==s)&ct.county_fips.isin(cids)].merge(pop[['state_fips','county_fips','population_2024']],on=['state_fips','county_fips'],how='left'); a=c.groupby('year').apply(lambda g:np.average(g.site_mean,weights=g.population_2024),include_groups=False)
 add('Sensitivity: population-weighted monitored-county means (common counties)',s,a.loc[2023],a.loc[2024],siteyr[(siteyr.state_fips==s)&siteyr.eligible&(siteyr.year==2023)].shape[0],siteyr[(siteyr.state_fips==s)&siteyr.eligible&(siteyr.year==2024)].shape[0],len(cids),interpretation='2024 county population weights applied to county monitor means; not an exposure estimate.')
regional=pd.DataFrame(rows);regional.to_csv(out/'regional_change.csv',index=False,float_format='%.6f')
print(regional[['method','state','mean_2023_ug_m3','mean_2024_ug_m3','change_2024_minus_2023_ug_m3','percent_change','n_monitors_paired']].to_string(index=False))