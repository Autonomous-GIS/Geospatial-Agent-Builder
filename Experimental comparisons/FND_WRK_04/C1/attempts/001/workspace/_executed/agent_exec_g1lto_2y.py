import os,pandas as pd,numpy as np
from pathlib import Path
out=Path(os.environ['AGENT_WORKSPACE']); base=Path(os.environ['AGENT_DATA_DIR'])
r=pd.read_csv(out/'regional_change.csv')
# Add calendar-month-balanced and negative-value sensitivity rows to regional estimates
states={42:'Pennsylvania',53:'Washington'}; keys=['state_fips','county_fips','site_num']
df=pd.read_csv(base/'pm25_daily.csv');df['date']=pd.to_datetime(df.date_local,errors='coerce');df['year']=df.date.dt.year;df=df[df.state_fips.isin(states)&df.year.isin([2023,2024])&df.pm25_daily_mean.notna()].copy()
x=df[df.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])].copy();x['priority']=x.sample_duration.map({'24-HR BLK AVG':0,'24 HOUR':1});x=x.sort_values('priority').drop_duplicates(keys+['poc','date'])
# Monthly equal-month means, requiring >=75% daily coverage for a month and >=10 qualifying months each year
q=x.groupby(keys+['date','year'],as_index=False).pm25_daily_mean.mean();q['month']=q.date.dt.month
m=q.groupby(keys+['year','month']).agg(month_mean=('pm25_daily_mean','mean'),n_days=('date','nunique')).reset_index();m['coverage']=[row.n_days/pd.Period(f'{row.year}-{row.month:02d}').days_in_month for row in m.itertuples()];m=m[m.coverage>=.75]
my=m.groupby(keys+['year']).agg(site_mean=('month_mean','mean'),months=('month','nunique')).reset_index();cm=my.pivot(index=keys,columns='year',values='months');mi=cm.index[(cm[2023]>=10)&(cm[2024]>=10)]
# exclude negative input daily values as sensitivity
xn=x[x.pm25_daily_mean>=0];dn=xn.groupby(keys+['date','year'],as_index=False).pm25_daily_mean.mean();sn=dn.groupby(keys+['year']).pm25_daily_mean.mean() # unused
sy=dn.groupby(keys+['year']).agg(site_mean=('pm25_daily_mean','mean'),n_days=('date','nunique')).reset_index();sy['coverage']=sy.n_days/sy.year.map({2023:365,2024:366});cv=sy.pivot(index=keys,columns='year',values='coverage');ni=cv.index[(cv[2023]>=.75)&(cv[2024]>=.75)]
extra=[]
for method,data,idx,estcol,desc in [
('Sensitivity: calendar-month-balanced paired monitors (>=10 qualifying months)',my,mi,'site_mean','Equal-weight site means of monthly means; each qualifying month weighted equally; >=75% daily coverage in each month.'),
('Sensitivity: exclude negative daily inputs, paired >=75%',sy,ni,'site_mean','Recomputed after removing negative source records before daily aggregation; checks influence of negative values.')]:
 z=data.set_index(keys);z=z[z.index.isin(idx)].reset_index()
 for st in states:
  p=z[z.state_fips==st];a=p.groupby('year')[estcol].mean(); pair=p.groupby(keys).year.nunique().eq(2).sum()
  extra.append(dict(method=method,state=states[st],mean_2023_ug_m3=a.loc[2023],mean_2024_ug_m3=a.loc[2024],change_2024_minus_2023_ug_m3=a.loc[2024]-a.loc[2023],percent_change=(a.loc[2024]/a.loc[2023]-1)*100,n_monitors_2023=(p.year==2023).sum(),n_monitors_2024=(p.year==2024).sum(),n_monitors_paired=pair,interpretation=desc))
r=pd.concat([r,pd.DataFrame(extra)],ignore_index=True)
r['analysis_unit']='monitor site (county_fips + site_num)'
r.loc[r.method.str.contains('population-weighted'),'analysis_unit']='monitored county'
r['n_counties_paired']=np.nan
# common county count for pop weighted sensitivity based on its documented inclusion
ct=sy # irrelevant; calculate using eligible site means from primary source workflow
# County counts are populated only for population-weighted approach.
for idx,row in r[r.analysis_unit.eq('monitored county')].iterrows():
 st=42 if row.state=='Pennsylvania' else 53
 elig=r[(r.state==row.state)&r.method.eq('Sensitivity: population-weighted monitored-county means (common counties)')].iloc[0]
 # build 75%-eligible common monitored counties from main daily series
 # (whether any eligible monitor in both years)
 a=q.groupby(keys+['year']).pm25_daily_mean.mean() if False else None
# Determine common counties based on valid site-years in primary data
main=q # q has all daily records (not monthly means) in context
sitey=q.groupby(keys+['year']).agg(mean=('pm25_daily_mean','mean'),nd=('date','nunique')).reset_index();sitey['cov']=sitey.nd/sitey.year.map({2023:365,2024:366}); sitey=sitey[sitey.cov>=.75]
cc=sitey.groupby(['state_fips','county_fips']).year.nunique();
for idx,row in r[r.analysis_unit.eq('monitored county')].iterrows():
 st=42 if row.state=='Pennsylvania' else 53
 r.loc[idx,'n_counties_paired']=int(((cc==2)&(cc.index.get_level_values(0)==st)).sum())
r.to_csv(out/'regional_change.csv',index=False,float_format='%.6f')
print('wrote',out/'regional_change.csv',len(r),'rows; monthly qualifying',len(mi))