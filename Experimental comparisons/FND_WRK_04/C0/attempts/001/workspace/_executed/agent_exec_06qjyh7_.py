import pandas as pd,numpy as np,os
out=os.environ['AGENT_WORKSPACE']; base=os.environ['AGENT_DATA_DIR']
old=pd.read_csv(os.path.join(out,'regional_change.csv'))
D=pd.read_csv(os.path.join(base,'pm25_daily.csv'),parse_dates=['date_local']); q=D[(D.state_fips.isin([42,53]))&D.sample_duration.isin(['24 HOUR','24-HR BLK AVG'])].copy(); q['year']=q.date_local.dt.year
sd=q.groupby(['state_fips','county_fips','site_num','date_local','year'],as_index=False).pm25_daily_mean.mean()
sy=sd.groupby(['state_fips','county_fips','site_num','year']).agg(site_mean=('pm25_daily_mean','mean'),valid_days=('pm25_daily_mean','size'),months=('date_local',lambda x:x.dt.month.nunique())).reset_index()
cp=sy.groupby(['state_fips','county_fips','year']).site_mean.mean().unstack('year'); sp=sy.pivot(index=['state_fips','county_fips','site_num'],columns='year',values='site_mean')
rows=[]
for (method,st),g in old.groupby(['estimator','state_fips'],sort=False):
 g=g.sort_values('year'); a23=float(g.loc[g.year==2023,'estimate'].iloc[0]); a24=float(g.loc[g.year==2024,'estimate'].iloc[0])
 sites23=sy[(sy.state_fips==st)&(sy.year==2023)][['county_fips','site_num']].drop_duplicates(); sites24=sy[(sy.state_fips==st)&(sy.year==2024)][['county_fips','site_num']].drop_duplicates()
 nmatched=np.nan
 if method=='Equal-weight matched monitoring sites':
  nmatched=len(sp.loc[st].dropna(subset=[2023,2024])); sites23=sites24=None
 elif method.startswith('Matched sites with >=180'):
  z=sy[sy.state_fips==st].pivot(index=['county_fips','site_num'],columns='year',values=['site_mean','valid_days']); m=(z['valid_days'][2023]>=180)&(z['valid_days'][2024]>=180); nmatched=int(m.sum()); sites23=sites24=None
 elif method.startswith('Matched sites with >=9'):
  z=sy[sy.state_fips==st].pivot(index=['county_fips','site_num'],columns='year',values=['site_mean','months']); m=(z['months'][2023]>=9)&(z['months'][2024]>=9); nmatched=int(m.sum()); sites23=sites24=None
 elif method.startswith('Matched sites,'):
  dur=method.split('only')[0].strip().replace('Matched sites, ','')
  x=D[(D.state_fips==st)&(D.sample_duration==dur)].copy(); x['year']=x.date_local.dt.year
  xd=x.groupby(['county_fips','site_num','year']).size().unstack('year'); nmatched=int(xd.dropna().shape[0]); sites23=sites24=None
 n23=len(sites23) if sites23 is not None else nmatched
 n24=len(sites24) if sites24 is not None else nmatched
 if method=='Equal-weight monitored counties (primary)' or method=='2024-population-weighted monitored counties':
  nc=len(cp.loc[st].dropna(subset=[2023,2024]))
 elif method=='Equal-weight matched monitoring sites': nc=sp.loc[st].dropna(subset=[2023,2024]).index.get_level_values('county_fips').nunique()
 elif method.startswith('Pooled station-day'): nc=sd[(sd.state_fips==st)&sd.year.isin([2023,2024])].county_fips.nunique()
 else: nc=old.loc[(old.estimator==method)&(old.state_fips==st),'n_counties'].iloc[0]
 rows.append(dict(estimator=method,state={42:'Pennsylvania',53:'Washington'}[st],state_fips=st,mean_2023=a23,mean_2024=a24,change_2024_minus_2023=a24-a23,absolute_change=abs(a24-a23),change_pct_of_2023=100*(a24-a23)/a23,unit='µg/m³',n_sites_2023=n23,n_sites_2024=n24,n_matched_sites=nmatched,n_monitored_counties=nc))
reg=pd.DataFrame(rows)
reg.to_csv(os.path.join(out,'regional_change.csv'),index=False,float_format='%.6f')
# Support matrix, with paired contrast and uncertainty/resampling
cmp=[]
for meth,g in reg.groupby('estimator',sort=False):
 p=g[g.state_fips==42].iloc[0]; w=g[g.state_fips==53].iloc[0]
 dp=p.change_2024_minus_2023; dw=w.change_2024_minus_2023; gap=abs(dp)-abs(dw)
 cmp.append(dict(analysis=meth,PA_change_ug_m3=dp,WA_change_ug_m3=dw,PA_minus_WA_signed_change_ug_m3=dp-dw,PA_absolute_change_ug_m3=abs(dp),WA_absolute_change_ug_m3=abs(dw),absolute_change_gap_PA_minus_WA=gap,larger_absolute_change='Pennsylvania' if gap>0 else 'Washington',PA_sites_2023=p.n_sites_2023,PA_sites_2024=p.n_sites_2024,WA_sites_2023=w.n_sites_2023,WA_sites_2024=w.n_sites_2024,PA_matched_sites=p.n_matched_sites,WA_matched_sites=w.n_matched_sites,PA_counties=p.n_monitored_counties,WA_counties=w.n_monitored_counties,diagnostic='Both annual means fell; a negative signed change contrast means PA declined more.'))
county_d={}; site_d={}
for st in [42,53]:
 c=cp.loc[st].dropna(subset=[2023,2024]); county_d[st]=(c[2024]-c[2023]).to_numpy()
 s=sp.loc[st].dropna(subset=[2023,2024]); site_d[st]=(s[2024]-s[2023]).to_numpy()
rng=np.random.default_rng(20260615); B=50000
bc={st:rng.choice(a,(B,len(a)),replace=True).mean(axis=1) for st,a in county_d.items()}; dc=bc[42]-bc[53]
bs={st:rng.choice(a,(B,len(a)),replace=True).mean(axis=1) for st,a in site_d.items()}; ds=bs[42]-bs[53]
for name,bootdiff,bootmeans,typ in [('County-resampling uncertainty (primary)',dc,bc,'county'),('Site-resampling uncertainty (site-level diagnostic)',ds,bs,'site')]:
 cmp.append(dict(analysis=name,PA_change_ug_m3=bootmeans[42].mean(),WA_change_ug_m3=bootmeans[53].mean(),PA_minus_WA_signed_change_ug_m3=bootdiff.mean(),PA_absolute_change_ug_m3=np.nan,WA_absolute_change_ug_m3=np.nan,absolute_change_gap_PA_minus_WA=np.nan,larger_absolute_change='Pennsylvania' if bootdiff.mean()<0 else 'Washington',PA_sites_2023=50,PA_sites_2024=50,WA_sites_2023=21,WA_sites_2024=22,PA_matched_sites=len(site_d[42]),WA_matched_sites=len(site_d[53]),PA_counties=len(county_d[42]),WA_counties=len(county_d[53]),diagnostic=f'50,000 independent within-state resamples of matched {typ}s; contrast 2.5–97.5%: [{np.quantile(bootdiff,.025):.3f}, {np.quantile(bootdiff,.975):.3f}] µg/m³; P(PA larger decline)={np.mean(bootdiff<0):.3f}. County bootstrap is descriptive, not a statewide design-based CI; site bootstrap also ignores within-county dependence.'))
# population coverage as context
pop=pd.read_csv(os.path.join(base,'county_population.csv')).set_index(['state_fips','county_fips']).population_2024
ct={}
for st in [42,53]:
 counties=cp.loc[st].dropna(subset=[2023,2024]).index
 ct[st]=(len(counties),pop.loc[st].reindex(counties).sum()/pop.loc[st].sum())
cmp.append(dict(analysis='Monitoring coverage (context only)',PA_change_ug_m3=np.nan,WA_change_ug_m3=np.nan,PA_minus_WA_signed_change_ug_m3=np.nan,PA_absolute_change_ug_m3=np.nan,WA_absolute_change_ug_m3=np.nan,absolute_change_gap_PA_minus_WA=np.nan,larger_absolute_change='Not applicable',PA_sites_2023=50,PA_sites_2024=50,WA_sites_2023=21,WA_sites_2024=22,PA_matched_sites=50,WA_matched_sites=20,PA_counties=ct[42][0],WA_counties=ct[53][0],diagnostic=f'Paired monitored counties: PA {ct[42][0]}/67, WA {ct[53][0]}/39. These counties contain {ct[42][1]:.1%} of PA and {ct[53][1]:.1%} of WA 2024 population. This is geographic coverage, not evidence of representativeness or population-weighted exposure.'))
for name,detail in [
 ('Input filtering',f'Input has {len(D):,} rows; retained 24 HOUR and 24-HR BLK AVG records for daily comparison, then averaged repeated POC/duration records to one site-day. Excluded {int((D.sample_duration=="1 HOUR").sum()):,} 1 HOUR records because they are not 24-hour daily readings.'),
 ('Geographic scope','Monitor-derived results cover monitored counties/sites only. The population-weighted sensitivity weights county annual means using 2024 population among monitored counties; it is not a full-state concentration or an estimate of personal exposure.'),
 ('Interpretation','Annual arithmetic means of recorded 24-hour PM2.5 concentrations; no adjustment for weather, exceptional events, monitor placement/network changes, or completeness. Descriptive change, not causal attribution.')]:
 cmp.append(dict(analysis=name,PA_change_ug_m3=np.nan,WA_change_ug_m3=np.nan,PA_minus_WA_signed_change_ug_m3=np.nan,PA_absolute_change_ug_m3=np.nan,WA_absolute_change_ug_m3=np.nan,absolute_change_gap_PA_minus_WA=np.nan,larger_absolute_change='Not applicable',PA_sites_2023=np.nan,PA_sites_2024=np.nan,WA_sites_2023=np.nan,WA_sites_2024=np.nan,PA_matched_sites=np.nan,WA_matched_sites=np.nan,PA_counties=np.nan,WA_counties=np.nan,diagnostic=detail))
support=pd.DataFrame(cmp)
support.to_csv(os.path.join(out,'comparison_support.csv'),index=False,float_format='%.6f')
print(reg[['estimator','state','n_sites_2023','n_sites_2024','n_matched_sites','n_monitored_counties']].to_string(index=False))
print(support[support.analysis.str.contains('uncertainty|coverage')][['analysis','PA_minus_WA_signed_change_ug_m3','diagnostic']].to_string(index=False))