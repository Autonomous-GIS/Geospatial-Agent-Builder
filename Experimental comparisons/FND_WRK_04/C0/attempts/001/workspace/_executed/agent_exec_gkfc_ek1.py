import pandas as pd,numpy as np,os
out=os.environ['AGENT_WORKSPACE']; base=os.environ['AGENT_DATA_DIR']
Rold=pd.read_csv(os.path.join(out,'regional_change.csv'))
# reshape estimates wide, accurate site counts including site key county+site
D=pd.read_csv(os.path.join(base,'pm25_daily.csv'),parse_dates=['date_local'])
q=D[(D.state_fips.isin([42,53])) & D.sample_duration.isin(['24 HOUR','24-HR BLK AVG'])].copy(); q['year']=q.date_local.dt.year
sd=q.groupby(['state_fips','county_fips','site_num','date_local','year'],as_index=False).pm25_daily_mean.mean()
sy=sd.groupby(['state_fips','county_fips','site_num','year']).agg(site_mean=('pm25_daily_mean','mean'),valid_days=('pm25_daily_mean','size'),months=('date_local',lambda x:x.dt.month.nunique())).reset_index()
cp=sy.groupby(['state_fips','county_fips','year']).site_mean.mean().unstack('year')
sp=sy.pivot(index=['state_fips','county_fips','site_num'],columns='year',values='site_mean')
pop=pd.read_csv(os.path.join(base,'county_population.csv')).set_index(['state_fips','county_fips']).population_2024
# reconstruct estimates from old, grouped
est=[]
for (method,st),g in Rold.groupby(['estimator','state_fips'],sort=False):
 g=g.sort_values('year')
 a23=float(g.loc[g.year==2023,'estimate'].iloc[0]); a24=float(g.loc[g.year==2024,'estimate'].iloc[0])
 if method=='Equal-weight monitored counties (primary)':
  counties=cp.loc[st].dropna(subset=[2023,2024]); sites=sy[(sy.state_fips==st)&sy.year.isin([2023,2024])][['county_fips','site_num']].drop_duplicates()
 elif method=='2024-population-weighted monitored counties':
  counties=cp.loc[st].dropna(subset=[2023,2024]); sites=sy[(sy.state_fips==st)&sy.year.isin([2023,2024])][['county_fips','site_num']].drop_duplicates()
 elif method=='Equal-weight matched monitoring sites':
  ss=sp.loc[st].dropna(subset=[2023,2024]); counties=ss; sites=ss.reset_index()[['county_fips','site_num']].drop_duplicates()
 elif method=='Pooled station-day average (sensitivity)':
  sites=sd[(sd.state_fips==st)&sd.year.isin([2023,2024])][['county_fips','site_num']].drop_duplicates(); counties=sites.county_fips.nunique()
 elif method.startswith('Matched sites with >=180'):
  zz=sy[sy.state_fips==st].pivot(index=['county_fips','site_num'],columns='year',values=['site_mean','valid_days'])
  m=(zz['valid_days'][2023]>=180)&(zz['valid_days'][2024]>=180); sites=zz.loc[m].reset_index()[['county_fips','site_num']]; counties=sites.county_fips.nunique()
 elif method.startswith('Matched sites with >=9'):
  zz=sy[sy.state_fips==st].pivot(index=['county_fips','site_num'],columns='year',values=['site_mean','months'])
  m=(zz['months'][2023]>=9)&(zz['months'][2024]>=9); sites=zz.loc[m].reset_index()[['county_fips','site_num']]; counties=sites.county_fips.nunique()
 elif method.startswith('Matched sites,'):
  dur=method.split('only')[0].strip().replace('Matched sites, ','')
  x=D[(D.state_fips==st)&(D.sample_duration==dur)].copy(); x['year']=x.date_local.dt.year
  sites=x[['county_fips','site_num']].drop_duplicates()
  # matched counts only
  xd=x.groupby(['county_fips','site_num','year']).size().unstack('year')
  sites=xd.dropna().reset_index()[['county_fips','site_num']]; counties=sites.county_fips.nunique()
 else: raise ValueError(method)
 nsite=len(sites) if isinstance(sites,pd.DataFrame) else int(sites)
 ncounty=(sites.county_fips.nunique() if isinstance(sites,pd.DataFrame) else int(counties))
 est.append(dict(estimator=method,state={42:'Pennsylvania',53:'Washington'}[st],state_fips=st,mean_2023=a23,mean_2024=a24,change_2024_minus_2023=a24-a23,absolute_change=abs(a24-a23),change_pct_of_2023=100*(a24-a23)/a23,unit='µg/m³',n_matched_sites=nsite,n_monitored_counties=ncounty))
reg=pd.DataFrame(est)
reg.to_csv(os.path.join(out,'regional_change.csv'),index=False,float_format='%.6f')
# summary compare rows of sensitivity estimates
comp=[]
for method,g in reg.groupby('estimator',sort=False):
 p=float(g.loc[g.state_fips==42,'change_2024_minus_2023'].iloc[0]); w=float(g.loc[g.state_fips==53,'change_2024_minus_2023'].iloc[0])
 aa=float(abs(p)-abs(w))
 comp.append(dict(analysis=method,PA_change_ug_m3=p,WA_change_ug_m3=w,PA_minus_WA_signed_change_ug_m3=p-w,PA_absolute_change_ug_m3=abs(p),WA_absolute_change_ug_m3=abs(w),absolute_change_gap_PA_minus_WA=aa,larger_absolute_change='Pennsylvania' if aa>0 else 'Washington',PA_matched_sites=int(g.loc[g.state_fips==42,'n_matched_sites'].iloc[0]),WA_matched_sites=int(g.loc[g.state_fips==53,'n_matched_sites'].iloc[0]),PA_counties=int(g.loc[g.state_fips==42,'n_monitored_counties'].iloc[0]),WA_counties=int(g.loc[g.state_fips==53,'n_monitored_counties'].iloc[0]),diagnostic='Both annual means fell; larger absolute change denotes a larger decline.'))
# Primary county-level and site-level bootstrap for change contrast
county_d={}; site_d={}
for st in [42,53]:
 c=cp.loc[st].dropna(subset=[2023,2024]); county_d[st]=(c[2024]-c[2023]).to_numpy()
 s=sp.loc[st].dropna(subset=[2023,2024]); site_d[st]=(s[2024]-s[2023]).to_numpy()
rng=np.random.default_rng(20260615); B=50000
bc={st:rng.choice(a,(B,len(a)),replace=True).mean(axis=1) for st,a in county_d.items()}
dc=bc[42]-bc[53]
bs={st:rng.choice(a,(B,len(a)),replace=True).mean(axis=1) for st,a in site_d.items()}
ds=bs[42]-bs[53]
for typ,vals,note in [
 ('County-resampling uncertainty (primary)',dc,'50,000 independent within-state resamples of matched monitored counties; interval is descriptive, not a statewide design-based CI.'),
 ('Site-resampling uncertainty (site-level diagnostic)',ds,'50,000 independent within-state resamples of matched sites; sites within counties may be correlated, so county result is more cautious.')]:
 comp.append(dict(analysis=typ,PA_change_ug_m3=np.mean(bc[42] if typ.startswith('County') else bs[42]),WA_change_ug_m3=np.mean(bc[53] if typ.startswith('County') else bs[53]),PA_minus_WA_signed_change_ug_m3=np.mean(vals),PA_absolute_change_ug_m3=np.nan,WA_absolute_change_ug_m3=np.nan,absolute_change_gap_PA_minus_WA=np.nan,larger_absolute_change='Pennsylvania' if np.mean(vals)<0 else 'Washington',PA_matched_sites=len(site_d[42]),WA_matched_sites=len(site_d[53]),PA_counties=len(county_d[42]),WA_counties=len(county_d[53]),diagnostic=f'{note} Contrast 2.5–97.5%: [{np.quantile(vals,.025):.3f}, {np.quantile(vals,.975):.3f}] µg/m³; P(PA larger decline)={np.mean(vals<0):.3f}.'))
# add coverage row
popdf=pd.read_csv(os.path.join(base,'county_population.csv')).set_index(['state_fips','county_fips']).population_2024
coverage=[]
for st,total in [(42,67),(53,39)]:
 c=cp.loc[st].dropna(subset=[2023,2024])
 p=popdf.loc[st]
 share=p.reindex(c.index).sum()/p.sum()
 coverage.append(dict(analysis='Monitoring coverage (context only)',PA_change_ug_m3=np.nan,WA_change_ug_m3=np.nan,PA_minus_WA_signed_change_ug_m3=np.nan,PA_absolute_change_ug_m3=np.nan,WA_absolute_change_ug_m3=np.nan,absolute_change_gap_PA_minus_WA=np.nan,larger_absolute_change='Not applicable',PA_matched_sites=50,WA_matched_sites=20,PA_counties=len(c),WA_counties=len(cp.loc[53].dropna(subset=[2023,2024])),diagnostic=f'Paired monitored counties are {len(c)}/{total} in PA and {len(cp.loc[53].dropna(subset=[2023,2024]))}/39 in WA; these counties contain {share:.1%} of PA and {popdf.loc[53].reindex(cp.loc[53].dropna(subset=[2023,2024]).index).sum()/popdf.loc[53].sum():.1%} of WA 2024 population. County presence/population coverage do not establish representativeness or exposure weighting.'))
comp+=coverage
# add row count and omitted hourly note
for label,detail in [
 ('Input filtering',f'Input has {len(D):,} rows; retained 24 HOUR and 24-HR BLK AVG only for the main daily comparison, then averaged repeated POC/duration measurements to one site-day. Excluded {int((D.sample_duration=="1 HOUR").sum()):,} 1 HOUR records because they are not 24-hour daily measurements.'),
 ('Geographic scope', 'Recorded monitor concentrations for monitored counties/sites only. Population-weighted sensitivity is a weighted average of monitored-county means using 2024 population, not a county-level exposure estimate or full-state population-weighted concentration.'),
 ('Interpretation', 'Annual arithmetic means of recorded daily PM2.5 concentration; no adjustment for weather, exceptional events, monitor placement/network changes, or sampling completeness. Descriptive association, not causal attribution.')]:
 comp.append(dict(analysis=label,PA_change_ug_m3=np.nan,WA_change_ug_m3=np.nan,PA_minus_WA_signed_change_ug_m3=np.nan,PA_absolute_change_ug_m3=np.nan,WA_absolute_change_ug_m3=np.nan,absolute_change_gap_PA_minus_WA=np.nan,larger_absolute_change='Not applicable',PA_matched_sites=np.nan,WA_matched_sites=np.nan,PA_counties=np.nan,WA_counties=np.nan,diagnostic=detail))
C=pd.DataFrame(comp)
C.to_csv(os.path.join(out,'comparison_support.csv'),index=False,float_format='%.6f')
print('regional rows',len(reg),'support',len(C))
print(reg[['estimator','state','mean_2023','mean_2024','change_2024_minus_2023','n_matched_sites','n_monitored_counties']].to_string(index=False))
print(C[['analysis','PA_change_ug_m3','WA_change_ug_m3','PA_minus_WA_signed_change_ug_m3','absolute_change_gap_PA_minus_WA','larger_absolute_change','diagnostic']].to_string(index=False))