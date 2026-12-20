import os, pandas as pd, numpy as np
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(base/'pm25_daily.csv')
df['date']=pd.to_datetime(df.date_local, errors='coerce'); df['year']=df.date.dt.year
states={42:'Pennsylvania',53:'Washington'}
df=df[df.state_fips.isin(states)].copy()
# Ignore impossible/missing values; retain negatives as recorded (no unsupported clipping).
df=df[df.pm25_daily_mean.notna() & df.date.notna() & df.year.isin([2023,2024])].copy()
# Main comparable daily record: 24-hour block daily values / 24-hour values, excluding 1-hour daily summaries
# to prevent counting alternate temporal summaries of the same day as independent observations.
hr=df[df.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])].copy()
# If same POC/date has both formats, prefer block average; then collapse any duplicate rows at that level.
hr['priority']=hr.sample_duration.map({'24-HR BLK AVG':0,'24 HOUR':1})
hr=hr.sort_values('priority').drop_duplicates(['state_fips','county_fips','site_num','poc','date'],keep='first')
# site-date mean across POCs; station is county+site number within state
sitekey=['state_fips','county_fips','site_num']
daily=hr.groupby(sitekey+['date','year'],as_index=False).pm25_daily_mean.mean()
daily['month']=daily.date.dt.month
# annual coverage based on unique daily site dates
siteyr=daily.groupby(sitekey+['year']).agg(mean=('pm25_daily_mean','mean'),n_days=('date','nunique')).reset_index()
siteyr['coverage']=siteyr.n_days/siteyr.year.map({2023:365,2024:366})
siteyr['eligible']=siteyr.coverage>=.75
wide=siteyr.pivot(index=sitekey,columns='year',values='mean')
cov=siteyr.pivot(index=sitekey,columns='year',values='coverage')
common=wide.dropna(subset=[2023,2024]).index
eligible_common=cov.index[(cov.get(2023)>=.75)&(cov.get(2024)>=.75)]
# summaries

def stats_from_siteyr(z, label, scope):
    # z has eligible flag; returns equal monitor-weight state annual means
    zz=z[z.eligible].copy()
    vals=zz.groupby(['state_fips','year']).mean.mean()
    return vals

# primary: stations valid >=75% in both years (within-state fixed set)
prim_ids=set(eligible_common)
prim=siteyr.set_index(sitekey).loc[siteyr.set_index(sitekey).index.isin(prim_ids)].reset_index()
prim=prim[prim.eligible]
# expected state summaries
res=[]
def add(method, state, mean23, mean24, n23,n24, common_n, detail):
    res.append(dict(method=method,state=state,mean_2023_ug_m3=mean23,mean_2024_ug_m3=mean24,
                    change_2024_minus_2023_ug_m3=mean24-mean23,percent_change=(mean24/mean23-1)*100 if mean23 else np.nan,
                    n_monitors_2023=n23,n_monitors_2024=n24,n_monitors_paired=common_n,interpretation=detail))
for s,name in states.items():
 p=prim[prim.state_fips==s]
 a=p.groupby('year').mean.mean()
 n23=p[p.year==2023].shape[0]; n24=p[p.year==2024].shape[0]
 npair=p.groupby(sitekey).year.nunique().eq(2).sum()
 add('Primary: paired monitors, >=75% annual daily coverage',name,a.loc[2023],a.loc[2024],n23,n24,npair,'Equal-weight mean of monitor annual daily means; identical eligible monitor set both years.')
# unpaired eligible site set each year
for s,name in states.items():
 p=siteyr[(siteyr.state_fips==s)&siteyr.eligible]
 a=p.groupby('year').mean.mean()
 pair=p.groupby(sitekey).year.nunique().eq(2).sum()
 add('Sensitivity: all eligible monitors, year-specific network',name,a.loc[2023],a.loc[2024],p[p.year==2023].shape[0],p[p.year==2024].shape[0],pair,'Equal-weight monitor means; eligible monitors may differ by year.')
# paired sites no coverage threshold (sites with both years)
for s,name in states.items():
 p=siteyr.set_index(sitekey).loc[siteyr.set_index(sitekey).index.isin(common)].reset_index()
 p=p[p.state_fips==s]
 a=p.groupby('year').mean.mean()
 n=p.groupby(sitekey).year.nunique().eq(2).sum()
 add('Sensitivity: paired monitors, any nonzero annual coverage',name,a.loc[2023],a.loc[2024],p[p.year==2023].shape[0],p[p.year==2024].shape[0],n,'Equal-weight monitor means; no minimum completeness threshold.')
# pooled daily measurements among primary paired monitor set
for s,name in states.items():
 ids=[i for i in prim_ids if i[0]==s]
 p=daily.set_index(sitekey).loc[daily.set_index(sitekey).index.isin(ids)].reset_index()
 a=p.groupby('year').pm25_daily_mean.mean()
 add('Sensitivity: pooled daily values at primary monitor set',name,a.loc[2023],a.loc[2024],p[p.year==2023][sitekey].drop_duplicates().shape[0],p[p.year==2024][sitekey].drop_duplicates().shape[0],len(ids),'Daily observations pooled, so monitors with more valid days have greater weight.')
# 1 hour daily summaries alone, processed site-date; sensitivity duration
h1=df[df.sample_duration=='1 HOUR'].copy()
h1=h1.groupby(sitekey+['date','year'],as_index=False).pm25_daily_mean.mean()
h1s=h1.groupby(sitekey+['year']).agg(mean=('pm25_daily_mean','mean'),n_days=('date','nunique')).reset_index(); h1s['coverage']=h1s.n_days/h1s.year.map({2023:365,2024:366}); h1s['eligible']=h1s.coverage>=.75
h1cov=h1s.pivot(index=sitekey,columns='year',values='coverage'); h1eligible=h1cov.index[(h1cov.get(2023)>=.75)&(h1cov.get(2024)>=.75)]
for s,name in states.items():
 p=h1s.set_index(sitekey).loc[h1s.set_index(sitekey).index.isin(h1eligible)].reset_index(); p=p[(p.state_fips==s)&p.eligible]
 a=p.groupby('year').mean.mean(); n=p.groupby(sitekey).year.nunique().eq(2).sum()
 add('Sensitivity: 1-hour-derived daily summaries, paired >=75%',name,a.loc[2023],a.loc[2024],len(p[p.year==2023]),len(p[p.year==2024]),n,'Separate duration family; daily means derived from 1-hour records, not blended with 24-hour records.')
# county-population-weighted sensitivity: average monitor annual means by county, common measured counties and >=75% monitors
pop=pd.read_csv(base/'county_population.csv'); pop['state_fips']=pop.state_fips.astype(int); pop['county_fips']=pop.county_fips.astype(int)
# County annual average of eligible monitor annual means; retain counties observed both years
ct=siteyr[siteyr.eligible].groupby(['state_fips','county_fips','year']).mean.mean().reset_index()
ctw=ct.pivot(index=['state_fips','county_fips'],columns='year',values='mean').dropna()
for s,name in states.items():
 cids=ctw.loc[s].index if s in ctw.index.get_level_values(0) else []
 c=ct[ct.state_fips.eq(s)&ct.county_fips.isin(cids)].merge(pop[['state_fips','county_fips','population_2024']],on=['state_fips','county_fips'],how='left')
 a=c.assign(w=c.population_2024*c['mean']).groupby('year').apply(lambda g:g.w.sum()/g.population_2024.sum(),include_groups=False)
 add('Sensitivity: population-weighted monitored-county means (common counties)',name,a.loc[2023],a.loc[2024],siteyr[(siteyr.state_fips==s)&siteyr.eligible&(siteyr.year==2023)].shape[0],siteyr[(siteyr.state_fips==s)&siteyr.eligible&(siteyr.year==2024)].shape[0],len(cids),'County monitor means weighted by 2024 county population; only common monitored counties; NOT population exposure estimate.')

regional=pd.DataFrame(res)
regional.to_csv(out/'regional_change.csv',index=False,float_format='%.6f')
print(regional[['method','state','mean_2023_ug_m3','mean_2024_ug_m3','change_2024_minus_2023_ug_m3','percent_change','n_monitors_paired']].to_string(index=False))
