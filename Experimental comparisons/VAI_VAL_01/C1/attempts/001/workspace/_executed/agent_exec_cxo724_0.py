import os,pandas as pd,numpy as np,geopandas as gpd
from scipy.stats import pearsonr,spearmanr
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
acs=pd.read_csv(os.path.join(D,'acs_fl.csv'),dtype={'GEOID':str,'state':str,'county':str,'tract':str}); acs['county']=acs.county.str.zfill(3)
acs_agg=acs.groupby('county',as_index=False).agg(acs_tract_count=('GEOID','nunique'),acs_population_sum=('total_population_est','sum'),poverty_universe_est=('poverty_universe_est','sum'),below_poverty_est=('below_poverty_est','sum'))
acs_agg['poverty_rate_pct']=100*acs_agg.below_poverty_est/acs_agg.poverty_universe_est
bound=gpd.read_file(os.path.join(D,'counties.geojson')); bound=bound[bound.STATEFP.astype(str).str.zfill(2).eq('12')].copy(); bound['county']=bound.GEOID.astype(str).str[-3:]
out=bound[['county','NAME']].merge(acs_agg,on='county',how='left',validate='one_to_one').rename(columns={'NAME':'county_name'})
pm=pd.read_csv(os.path.join(D,'pm25_daily.csv'));pm=pm[pm.state_fips.eq(12)].copy();pm['county']=pm.county_fips.astype(int).astype(str).str.zfill(3);pm['date']=pd.to_datetime(pm.date_local);pm['year']=pm.date.dt.year
pm['site_key']=pm.county+'_'+pm.site_num.astype(str)+'_'+pm.latitude.round(5).astype(str)+'_'+pm.longitude.round(5).astype(str)
annual=[]
for (county,year),g in pm.groupby(['county','year']):
 sd=g.groupby(['site_key','date'],as_index=False).pm25_daily_mean.mean()
 site=sd.groupby('site_key').agg(site_mean=('pm25_daily_mean','mean'),days=('date','nunique'))
 annual.append({'county':county,'year':int(year),'site_balanced_mean':site.site_mean.mean(),'record_weighted_mean':g.pm25_daily_mean.mean(),'records':len(g),'sites':len(site),'site_days':len(sd),'days':sd.date.nunique(),'months':sd.date.dt.month.nunique(),'first':g.date.min().strftime('%Y-%m-%d'),'last':g.date.max().strftime('%Y-%m-%d')})
annual=pd.DataFrame(annual)
for y in [2023,2024]:
 a=annual[annual.year.eq(y)].set_index('county')
 for col,field in [('site_balanced_mean',f'pm{y}_site_balanced_mean_ug_m3'),('record_weighted_mean',f'pm{y}_record_weighted_mean_ug_m3'),('records',f'pm{y}_record_count'),('sites',f'pm{y}_site_count'),('site_days',f'pm{y}_site_day_count'),('days',f'pm{y}_days_covered'),('months',f'pm{y}_months_covered'),('first',f'pm{y}_first_date'),('last',f'pm{y}_last_date')]: out[field]=out.county.map(a[col])
 out[f'pm{y}_day_coverage_pct']=100*out[f'pm{y}_days_covered']/(366 if y==2024 else 365)
out['eligible_2023_comparison_75pct_days']=out.pm2023_days_covered.ge(274)
out['pm_monitor_available_any_year']=out[['pm2023_record_count','pm2024_record_count']].notna().any(axis=1)
sites=pm.drop_duplicates(['county','site_key'])
pts=gpd.GeoDataFrame(sites[['county','year','site_num','latitude','longitude']].copy(),geometry=gpd.points_from_xy(sites.longitude,sites.latitude),crs='EPSG:4326')
j=gpd.sjoin(pts,bound[['GEOID','geometry']],how='left',predicate='within')
mis=j[j.GEOID.notna() & (j.GEOID.str[-3:]!=j.county)]
out['pm_site_point_county_mismatch_site_count']=out.county.map(mis.groupby('county').size().to_dict()).fillna(0).astype(int)
for c in [c for c in out if c.endswith('_mean_ug_m3') or c.endswith('_pct') or c=='poverty_rate_pct']:
 out[c]=out[c].round(4)
out.to_csv(os.path.join(W,'fl_evidence_coverage.csv'),index=False,na_rep='')
m=out[out.eligible_2023_comparison_75pct_days]; all16=out[out.pm2023_site_balanced_mean_ug_m3.notna()]
print('out',out.shape,'county years',annual.groupby('year').county.nunique().to_dict(),'eligible',len(m))
print('corr eligible',pearsonr(m.pm2023_site_balanced_mean_ug_m3,m.poverty_rate_pct).statistic,spearmanr(m.pm2023_site_balanced_mean_ug_m3,m.poverty_rate_pct).statistic)
print('all16',pearsonr(all16.pm2023_site_balanced_mean_ug_m3,all16.poverty_rate_pct).statistic,spearmanr(all16.pm2023_site_balanced_mean_ug_m3,all16.poverty_rate_pct).statistic)
print('rawweight eligible',pearsonr(m.pm2023_record_weighted_mean_ug_m3,m.poverty_rate_pct).statistic,spearmanr(m.pm2023_record_weighted_mean_ug_m3,m.poverty_rate_pct).statistic)
print('comparison rows details')
print(m.loc[:,['county','county_name','poverty_rate_pct','pm2023_site_balanced_mean_ug_m3','pm2023_days_covered','pm2023_site_count']].sort_values('poverty_rate_pct').to_string(index=False))
print('mismatch',mis[['county','site_num','year','GEOID']].to_dict('records'))