import pandas as pd,numpy as np,os
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'),parse_dates=['date_local'])
q=D[(D.state_fips.isin([42,53])) & D.sample_duration.isin(['24 HOUR','24-HR BLK AVG'])].copy(); q['year']=q.date_local.dt.year
sd=q.groupby(['state_fips','county_fips','site_num','date_local','year'],as_index=False).pm25_daily_mean.mean()
sy=sd.groupby(['state_fips','county_fips','site_num','year']).agg(m=('pm25_daily_mean','mean'),n=('pm25_daily_mean','size'),mo=('date_local',lambda x:x.dt.month.nunique())).reset_index()
cy=sy.groupby(['state_fips','county_fips','year']).m.mean().unstack('year')
site=sy.pivot(index=['state_fips','county_fips','site_num'],columns='year',values='m')
rng=np.random.default_rng(202606)
# bootstrap county independent per state, matched county changes
C={st:(cy.loc[st].dropna()[2024]-cy.loc[st].dropna()[2023]).to_numpy() for st in [42,53]}
B=50000
boot={}
for st,v in C.items(): boot[st]=rng.choice(v,(B,len(v)),replace=True).mean(axis=1)
diff=boot[42]-boot[53]
print('county means', {s:(v.mean(),np.quantile(v,[.025,.975]).tolist()) for s,v in boot.items()})
print('diff percentile',diff.mean(),np.quantile(diff,[.025,.975]),'P PA more decline',np.mean(diff<0))
# paired site bootstrap
S={st:(site.loc[st].dropna()[2024]-site.loc[st].dropna()[2023]).to_numpy() for st in [42,53]}
bS={st:rng.choice(v,(B,len(v)),replace=True).mean(axis=1) for st,v in S.items()}
d=bS[42]-bS[53]
print('site changes', {s:(v.mean(),np.quantile(v,[.025,.975]).tolist()) for s,v in bS.items()})
print('site diff',d.mean(),np.quantile(d,[.025,.975]),np.mean(d<0))
# County changes details
for st,v in C.items(): print(st,'count',len(v),'neg',sum(v<0),'median',np.median(v),'mean',v.mean())
# coverage counties annual and population coverage
pop=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'county_population.csv'))
for st,total in [(42,67),(53,39)]:
 c=cy.loc[st].dropna()
 p=pop[pop.state_fips==st].set_index('county_fips').population_2024
 print(st,'coverage counties',len(c), '/',total,'pop monitored share',p.loc[p.index.intersection(c.index)].sum()/p.sum(), 'sites', sy[sy.state_fips==st].groupby('year').size().to_dict())
