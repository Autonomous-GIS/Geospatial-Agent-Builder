import os, pandas as pd, numpy as np, json, math
from scipy.stats import pearsonr, spearmanr
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
# County socioeconomic sums from tract estimates
acs=pd.read_csv(os.path.join(D,'acs_fl.csv'),dtype={'state':str,'county':str,'GEOID':str})
acs['county']=acs['county'].str.zfill(3)
acs_county=acs.groupby('county',as_index=False).agg(
    acs_tract_count=('GEOID','nunique'),
    acs_population_est_sum=('total_population_est','sum'),
    poverty_universe_est=('poverty_universe_est','sum'),
    below_poverty_est=('below_poverty_est','sum'))
acs_county['poverty_rate_pct']=100*acs_county['below_poverty_est']/acs_county['poverty_universe_est'].replace(0,np.nan)
# County names + all FL counties
import geopandas as gpd
cg=gpd.read_file(os.path.join(D,'counties.geojson'))
cg=cg[cg['STATEFP'].astype(str).str.zfill(2)=='12'].copy()
cg['county']=cg['COUNTYFP'].astype(str).str.zfill(3)
# PM: exclude 1-HOUR to avoid duplicating daily 24-HR block averages at same monitor/date;
# include both explicit daily-average durations and collapse concurrent POCs/durations.
pm=pd.read_csv(os.path.join(D,'pm25_daily.csv'))
x=pm[(pm.state_fips==12)&pm.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])].copy()
x=x[x.pm25_daily_mean.notna() & np.isfinite(x.pm25_daily_mean)]
x['county']=x.county_fips.map(lambda z:f'{int(z):03d}')
x['year']=pd.to_datetime(x.date_local).dt.year
site_day=x.groupby(['county','site_num','date_local','year'],as_index=False).agg(pm25_daily_mean=('pm25_daily_mean','mean'))
# County-year values: first average days within site, then equal-weight monitor sites.
site_year=site_day.groupby(['county','site_num','year'],as_index=False).agg(site_year_mean=('pm25_daily_mean','mean'))
county_year=site_year.groupby(['county','year'],as_index=False).agg(pm25_county_mean=('site_year_mean','mean'))
annual=county_year.pivot(index='county',columns='year',values='pm25_county_mean').reset_index()
annual=annual.rename(columns={2023:'pm25_mean_2023_ug_m3',2024:'pm25_mean_2024_ug_m3'})
# Pooled period mean: within-site mean across available days; then equal-weight sites.
site_period=site_day.groupby(['county','site_num'],as_index=False).agg(site_period_mean=('pm25_daily_mean','mean'))
period=site_period.groupby('county',as_index=False).agg(pm25_mean_2023_2024_ug_m3=('site_period_mean','mean'))
coverage=site_day.groupby('county',as_index=False).agg(
    pm25_site_count=('site_num','nunique'),
    pm25_site_day_count=('pm25_daily_mean','size'),
    pm25_distinct_county_days=('date_local','nunique'),
    pm25_first_date=('date_local','min'), pm25_last_date=('date_local','max'))
# Year-specific date/site-day coverage
for yr in [2023,2024]:
    sub=site_day[site_day.year==yr].groupby('county').agg(
      **{f'pm25_county_days_{yr}':('date_local','nunique'),f'pm25_site_days_{yr}':('pm25_daily_mean','size'),f'pm25_sites_{yr}':('site_num','nunique')}).reset_index()
    coverage=coverage.merge(sub,on='county',how='outer')
out=cg[['county','NAME']].rename(columns={'NAME':'county_name'}).merge(acs_county,on='county',how='left').merge(coverage,on='county',how='left').merge(annual,on='county',how='left').merge(period,on='county',how='left')
# Null counts as zero for explicit coverage fields
for col in ['pm25_site_count','pm25_site_day_count','pm25_distinct_county_days','pm25_county_days_2023','pm25_site_days_2023','pm25_sites_2023','pm25_county_days_2024','pm25_site_days_2024','pm25_sites_2024']:
    out[col]=out[col].fillna(0).astype(int)
out['pm25_coverage_status']=np.where(out.pm25_site_count==0,'No eligible daily PM2.5 records',np.where(out.pm25_distinct_county_days<90,'Observed; sparse (<90 county-days)','Observed; >=90 county-days'))
# ensure all states and complete counties
cols=['county','county_name','acs_tract_count','acs_population_est_sum','poverty_universe_est','below_poverty_est','poverty_rate_pct','pm25_coverage_status','pm25_site_count','pm25_site_day_count','pm25_distinct_county_days','pm25_first_date','pm25_last_date','pm25_sites_2023','pm25_county_days_2023','pm25_site_days_2023','pm25_mean_2023_ug_m3','pm25_sites_2024','pm25_county_days_2024','pm25_site_days_2024','pm25_mean_2024_ug_m3','pm25_mean_2023_2024_ug_m3']
out=out[cols].sort_values('county')
path=os.path.join(W,'fl_evidence_coverage.csv'); out.to_csv(path,index=False,float_format='%.4f')
# Stats based on comparable counties (2yr means), plus annual sensitivities
joint=out.dropna(subset=['poverty_rate_pct','pm25_mean_2023_2024_ug_m3'])
r=pearsonr(joint.pm25_mean_2023_2024_ug_m3,joint.poverty_rate_pct); s=spearmanr(joint.pm25_mean_2023_2024_ug_m3,joint.poverty_rate_pct)
annual_stats={}
for yr,col in [(2023,'pm25_mean_2023_ug_m3'),(2024,'pm25_mean_2024_ug_m3')]:
 z=out.dropna(subset=['poverty_rate_pct',col]); pr=pearsonr(z[col],z.poverty_rate_pct); sr=spearmanr(z[col],z.poverty_rate_pct)
 annual_stats[yr]=(len(z),pr.statistic,pr.pvalue,sr.statistic,sr.pvalue,z[col].min(),z[col].max())
print('wrote',path,'rows',len(out),'all counties',len(cg),'tract rows',len(acs),'observed',len(joint),'sparse',sum(out.pm25_coverage_status.str.contains('sparse')))
print('period corr',len(joint),r.statistic,r.pvalue,s.statistic,s.pvalue,'pm range',joint.pm25_mean_2023_2024_ug_m3.min(),joint.pm25_mean_2023_2024_ug_m3.max(),'poverty range',joint.poverty_rate_pct.min(),joint.poverty_rate_pct.max())
print('annual stats',annual_stats)
print('county rows',out[out.pm25_site_count>0][['county','county_name','pm25_site_count','pm25_distinct_county_days','pm25_mean_2023_2024_ug_m3','poverty_rate_pct']].to_string(index=False))