import pandas as pd,numpy as np,os
base=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
D=pd.read_csv(os.path.join(base,'pm25_daily.csv'),parse_dates=['date_local'])
# Keep comparable 24-hour readings; collapse multiple POCs/duration records to one station-day.
q=D[(D.state_fips.isin([42,53])) & D.sample_duration.isin(['24 HOUR','24-HR BLK AVG'])].copy()
q['year']=q.date_local.dt.year
sd=q.groupby(['state_fips','county_fips','site_num','date_local','year'],as_index=False).pm25_daily_mean.mean()
sy=sd.groupby(['state_fips','county_fips','site_num','year']).agg(site_mean=('pm25_daily_mean','mean'),valid_days=('pm25_daily_mean','size'),months=('date_local',lambda x:x.dt.month.nunique())).reset_index()
# common paired site/county annual summaries
sp=sy.pivot(index=['state_fips','county_fips','site_num'],columns='year',values='site_mean')
cp=sy.groupby(['state_fips','county_fips','year']).site_mean.mean().unstack('year')
pop=pd.read_csv(os.path.join(base,'county_population.csv')).set_index(['state_fips','county_fips']).population_2024
# primary paired county method
methods=[]
# helper add annual means by state, paired sets
# county equal
for st in [42,53]:
 c=cp.loc[st].dropna(subset=[2023,2024])
 for year in [2023,2024]:
  methods.append(dict(estimator='Equal-weight monitored counties (primary)',state_fips=st,year=year,estimate=c[year].mean(),n_sites=int(sy[(sy.state_fips==st)&(sy.year==year)].site_num.nunique()),n_counties=len(c),weighting='each matched county equal; sites averaged within county'))
 # pop weight
 w=pop.loc[st].reindex(c.index).astype(float)
 for year in [2023,2024]:
  methods.append(dict(estimator='2024-population-weighted monitored counties',state_fips=st,year=year,estimate=np.average(c[year],weights=w),n_sites=int(sy[(sy.state_fips==st)&(sy.year==year)].site_num.nunique()),n_counties=len(c),weighting='2024 county population; monitored counties only'))
 # matched site
 s=sp.loc[st].dropna(subset=[2023,2024])
 for year in [2023,2024]:
  methods.append(dict(estimator='Equal-weight matched monitoring sites',state_fips=st,year=year,estimate=s[year].mean(),n_sites=len(s),n_counties=s.index.get_level_values('county_fips').nunique(),weighting='each site equal; same site set both years'))
 # pooled site-day
 for year in [2023,2024]:
  z=sd[(sd.state_fips==st)&(sd.year==year)]
  methods.append(dict(estimator='Pooled station-day average (sensitivity)',state_fips=st,year=year,estimate=z.pm25_daily_mean.mean(),n_sites=z.site_num.nunique(),n_counties=z.county_fips.nunique(),weighting='each station-day equal; site-day records'))
 # selected threshold site sample
 z=sy[sy.state_fips==st].pivot(index=['county_fips','site_num'],columns='year',values=['site_mean','valid_days','months'])
 for threshold,label,mask in [
  (180,'Matched sites with >=180 valid days in both years', (z['valid_days'][2023]>=180)&(z['valid_days'][2024]>=180)),
  (9,'Matched sites with >=9 observed months in both years',(z['months'][2023]>=9)&(z['months'][2024]>=9))]:
  zz=z.loc[mask]
  for year in [2023,2024]:
   methods.append(dict(estimator=label,state_fips=st,year=year,estimate=zz['site_mean'][year].mean(),n_sites=len(zz),n_counties=zz.index.get_level_values('county_fips').nunique(),weighting='equal sites; thresholds applied to each year'))
# duration-only sens
for duration in ['24-HR BLK AVG','24 HOUR']:
 x=q[q.sample_duration==duration]
 xsd=x.groupby(['state_fips','county_fips','site_num','date_local','year'],as_index=False).pm25_daily_mean.mean()
 xsy=xsd.groupby(['state_fips','county_fips','site_num','year']).pm25_daily_mean.mean().unstack('year')
 for st in [42,53]:
  if st not in xsy.index.get_level_values(0): continue
  a=xsy.loc[st].dropna(subset=[2023,2024])
  for year in [2023,2024]:
   methods.append(dict(estimator=f'Matched sites, {duration} only',state_fips=st,year=year,estimate=a[year].mean(),n_sites=len(a),n_counties=a.index.get_level_values('county_fips').nunique(),weighting='equal matched sites; one duration class'))
R=pd.DataFrame(methods)
# attach deltas and relative pct within estimator/state, then write with comparison fields
R['change_2024_minus_2023']=R.groupby(['estimator','state_fips']).estimate.transform(lambda x: x.iloc[-1]-x.iloc[0]) # order might wrong depending row order yes year ascending
R['change_pct_of_2023']=R.groupby(['estimator','state_fips']).estimate.transform(lambda x:100*(x.iloc[-1]-x.iloc[0])/x.iloc[0])
R['absolute_change']=R.change_2024_minus_2023.abs()
R['unit']='µg/m³'
R['state']=R.state_fips.map({42:'Pennsylvania',53:'Washington'})
R=R[['estimator','state','state_fips','year','estimate','change_2024_minus_2023','absolute_change','change_pct_of_2023','unit','n_sites','n_counties','weighting']]
R.to_csv(os.path.join(out,'regional_change.csv'),index=False,float_format='%.6f')
# Build comparisons and support rows; calculate annual changes from table by order
comp=[]
for est,grp in R.groupby('estimator',sort=False):
 d={}
 for st in [42,53]:
  g=grp[grp.state_fips==st].sort_values('year')
  if len(g)==2:
   d[st]=(float(g.iloc[1].estimate-g.iloc[0].estimate), int(g.iloc[0].n_sites), int(g.iloc[0].n_counties))
 if len(d)==2:
  p,w=d[42][0],d[53][0]
  comp.append(dict(sensitivity=est,PA_change_ug_m3=p,WA_change_ug_m3=w,PA_minus_WA_signed_change_ug_m3=p-w,PA_abs_change_ug_m3=abs(p),WA_abs_change_ug_m3=abs(w),absolute_change_gap_PA_minus_WA=abs(p)-abs(w),larger_absolute_change='Pennsylvania' if abs(p)>abs(w) else 'Washington',same_as_primary=(abs(p)>abs(w)),PA_sites=d[42][1],WA_sites=d[53][1],PA_counties=d[42][2],WA_counties=d[53][2],interpretation='Both changes are declines; lower signed change means larger decline.'))
C=pd.DataFrame(comp)
