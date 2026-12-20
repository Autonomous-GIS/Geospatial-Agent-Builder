import os,pandas as pd,numpy as np
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); df=pd.read_csv(base/'pm25_daily.csv');df['date']=pd.to_datetime(df.date_local);df['year']=df.date.dt.year; df=df[df.state_fips.isin([42,53])&df.year.isin([2023,2024])]
print('dates',df.date.min(),df.date.max(),'negative',int((df.pm25_daily_mean<0).sum()),'zero',int((df.pm25_daily_mean==0).sum()),'rows by state/year')
print(df.groupby(['state_fips','year']).agg(rows=('date','size'),stations=('site_num','nunique'),negatives=('pm25_daily_mean',lambda x:(x<0).sum())).to_string())
# Rebuild selected daily + monthly balanced
keys=['state_fips','county_fips','site_num']; x=df[df.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])].copy(); x['priority']=x.sample_duration.map({'24-HR BLK AVG':0,'24 HOUR':1});x=x.sort_values('priority').drop_duplicates(keys+['poc','date']);daily=x.groupby(keys+['date','year'],as_index=False).pm25_daily_mean.mean();daily['month']=daily.date.dt.month
monthly=daily.groupby(keys+['year','month']).agg(mmean=('pm25_daily_mean','mean'),nd=('date','nunique')).reset_index(); monthdays={(y,m):pd.Period(f'{y}-{m:02d}').days_in_month for y in [2023,2024] for m in range(1,13)};monthly['mcov']=[r.nd/monthdays[(r.year,r.month)] for r in monthly.itertuples()]; monthly=monthly[monthly.mcov>=.75]
mb=monthly.groupby(keys+['year']).agg(ann=('mmean','mean'),n_months=('month','nunique')).reset_index();cov=mb.pivot(index=keys,columns='year',values='n_months');eligible=cov.index[(cov[2023]>=10)&(cov[2024]>=10)]; mb=mb.set_index(keys); mb=mb[mb.index.isin(eligible)].reset_index()
print('monthly eligible site count',len(eligible))
for s,nm in [(42,'PA'),(53,'WA')]:
 z=mb[(mb.state_fips==s)]; a=z.groupby('year').ann.mean(); print(nm,len(z[z.year==2023]),len(z[z.year==2024]),a.to_dict(),a[2024]-a[2023])
# Primary bootstrap
sitedaily=x.groupby(keys+['date','year'],as_index=False).pm25_daily_mean.mean()
sy=sitedaily.groupby(keys+['year']).agg(val=('pm25_daily_mean','mean'),nd=('date','nunique')).reset_index();sy['cov']=sy.nd/sy.year.map({2023:365,2024:366}); c=sy.pivot(index=keys,columns='year',values='cov'); elig=c.index[(c[2023]>=.75)&(c[2024]>=.75)];s=sy.set_index(keys);s=s[s.index.isin(elig)].reset_index(); w=s.pivot(index=keys,columns='year',values='val')
state_deltas={}
for st in [42,53]:
 q=w.loc[[i for i in w.index if i[0]==st]]; dif=(q[2024]-q[2023]).to_numpy();state_deltas[st]=dif;print(st,'n',len(dif),'mean delta',dif.mean(),'sd',dif.std(ddof=1),'median',np.median(dif),'site delta quantiles',np.quantile(dif,[0,.25,.5,.75,1]))
rng=np.random.default_rng(20250308); B=50000
boot=np.empty(B)
a=state_deltas[42];b=state_deltas[53]
for i in range(B): boot[i]=rng.choice(a,len(a),replace=True).mean()-rng.choice(b,len(b),replace=True).mean()
print('difference',a.mean()-b.mean(),'CI',np.quantile(boot,[.025,.975]),'P(PA decline larger)',(boot<0).mean())
