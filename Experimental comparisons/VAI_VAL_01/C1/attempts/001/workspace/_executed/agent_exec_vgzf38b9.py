import pandas as pd, numpy as np, os, json, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
acs=pd.read_csv(os.path.join(D,'acs_fl.csv'),dtype={'GEOID':str,'state':str,'county':str,'tract':str})
acs['county']=acs['county'].str.zfill(3)
agg=acs.groupby('county',as_index=False).agg(tract_count=('GEOID','nunique'),tract_pop_sum=('total_population_est','sum'),poverty_universe_est=('poverty_universe_est','sum'),below_poverty_est=('below_poverty_est','sum'),median_tract_hh_income_mean=('median_household_income_usd_est','mean'))
agg['poverty_rate_pct']=100*agg.below_poverty_est/agg.poverty_universe_est
# county geometry names and count
co=gpd.read_file(os.path.join(D,'counties.geojson'))
co=co[co.STATEFP.astype(str).str.zfill(2).eq('12')][['GEOID','NAME']].copy();co['county']=co.GEOID.astype(str).str[-3:]
print('Florida geo',len(co),'ACS',len(agg),'missing',set(co.county)-set(agg.county),set(agg.county)-set(co.county))
pm=pd.read_csv(os.path.join(D,'pm25_daily.csv'))
pm=pm[pm.state_fips.eq(12)].copy(); pm['county']=pm.county_fips.astype(int).astype(str).str.zfill(3)
pm['date']=pd.to_datetime(pm.date_local); pm['year']=pm.date.dt.year
# annual: collapse records/Poc to site-date. site definition monitor site (county, site_num, coordinates)
pm['site_key']=pm.county+'_'+pm.site_num.astype(str)+'_'+pm.latitude.round(5).astype(str)+'_'+pm.longitude.round(5).astype(str)
print('FL units',pm.units.unique(), 'durations',pm.sample_duration.value_counts().to_dict())
records=[]
for (county,year),g in pm.groupby(['county','year']):
 sd=g.groupby(['site_key','date'],as_index=False).pm25_daily_mean.mean()
 site=sd.groupby('site_key').agg(site_mean=('pm25_daily_mean','mean'),site_days=('date','nunique'))
 records.append(dict(county=county,year=year,pm_mean_site_balanced=site.site_mean.mean(),pm_mean_record_weighted=g.pm25_daily_mean.mean(),pm_record_count=len(g),pm_site_count=len(site),pm_site_days=len(sd),pm_days_covered=sd.date.nunique(),pm_first_date=g.date.min().date().isoformat(),pm_last_date=g.date.max().date().isoformat(),pm_max_site_days=int(site.site_days.max()),pm_min_site_days=int(site.site_days.min())))
ps=pd.DataFrame(records)
print('2023 compare summary')
merged=ps[ps.year==2023].merge(agg,on='county')
merged['coverage_pct']=100*merged.pm_days_covered/365
elig=merged[merged.pm_days_covered>=274]
print('all 2023',len(merged),'elig',len(elig))
from scipy.stats import pearsonr,spearmanr
for label, dat in [('>=274 days',elig),('all counties with 2023 PM',merged)]:
 print(label,'n',len(dat),'poverty',dat.poverty_rate_pct.min(),dat.poverty_rate_pct.max(),'PM',dat.pm_mean_site_balanced.min(),dat.pm_mean_site_balanced.max())
 print('pearson',pearsonr(dat.pm_mean_site_balanced,dat.poverty_rate_pct),'spearman',spearmanr(dat.pm_mean_site_balanced,dat.poverty_rate_pct))
 print('recordweighted',pearsonr(dat.pm_mean_record_weighted,dat.poverty_rate_pct),spearmanr(dat.pm_mean_record_weighted,dat.poverty_rate_pct))
 print(dat.sort_values('poverty_rate_pct')[['county','poverty_rate_pct','pm_mean_site_balanced','pm_days_covered','pm_site_count']].to_string(index=False))
