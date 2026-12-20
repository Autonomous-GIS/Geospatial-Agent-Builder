import os,json
from pathlib import Path
import pandas as pd,numpy as np,geopandas as gpd
from scipy.stats import pearsonr,spearmanr
r=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
p=pd.read_csv(r/'pm25_daily.csv',parse_dates=['date_local']); a=pd.read_csv(r/'acs_fl.csv'); c=gpd.read_file(r/'counties.geojson')
fl=p[p.state_fips.eq(12)].copy(); cf=c[c.STATEFP.astype(str).str.zfill(2).eq('12')].copy(); cf['county_fips_int']=cf.COUNTYFP.astype(int)
pts=gpd.GeoDataFrame(fl,geometry=gpd.points_from_xy(fl.longitude,fl.latitude),crs='EPSG:4326')
j=gpd.sjoin(pts,cf[['GEOID','county_fips_int','NAME','geometry']],how='left',predicate='within')
assert j.GEOID.notna().all() and j.index.is_unique
j['geom_county']=j.county_fips_int.astype(int); j['county_mismatch']=j.geom_county.ne(j.county_fips)
acs=a[a.state.eq(12)].copy(); acs['GEOID_s']=acs.GEOID.astype('int64').astype(str).str.zfill(11)
tg=gpd.read_file(r/'tracts_fl.gpkg',layer='tracts'); tg['GEOID_s']=tg.GEOID.astype(str).str.zfill(11)
tract_overlap=len(set(acs.GEOID_s)&set(tg.GEOID_s))
poverty=acs.groupby('county',as_index=False).agg(tract_count=('GEOID','size'),population_est=('total_population_est','sum'),poverty_universe_est=('poverty_universe_est','sum'),below_poverty_est=('below_poverty_est','sum'))
poverty['poverty_rate_pct']=100*poverty.below_poverty_est/poverty.poverty_universe_est
base=[]
for year in [2023,2024]:
 for county,g in j[j.date_local.dt.year.eq(year)].groupby('geom_county'):
  base.append({'county_fips':int(county),f'all_pm_records_{year}':len(g),f'all_pm_sites_{year}':g[['site_num','latitude','longitude']].drop_duplicates().shape[0],f'all_pm_dates_{year}':g.date_local.nunique(),f'pm_1h_records_{year}':int(g.sample_duration.eq('1 HOUR').sum()),f'pm_24hr_block_records_{year}':int(g.sample_duration.eq('24-HR BLK AVG').sum()),f'pm_24hr_records_{year}':int(g.sample_duration.eq('24 HOUR').sum()),f'county_code_mismatch_records_{year}':int(g.county_mismatch.sum())})
base=pd.DataFrame(base)
def summaries(dur):
 x=j[j.sample_duration.eq(dur)].copy() if dur else j[j.sample_duration.ne('1 HOUR')].copy()
 x['year']=x.date_local.dt.year
 keys=['geom_county','site_num','latitude','longitude','year','date_local']
 daily=x.groupby(keys,as_index=False).agg(pm25=('pm25_daily_mean','mean'),records=('pm25_daily_mean','size'))
 site=daily.groupby(['geom_county','site_num','latitude','longitude','year'],as_index=False).agg(site_mean=('pm25','mean'),site_days=('pm25','size'),records=('records','sum'))
 co=site.groupby(['geom_county','year'],as_index=False).agg(pm_site_equal=('site_mean','mean'),site_n=('site_num','size'),site_days=('site_days','sum'))
 day=daily.groupby(['geom_county','year'],as_index=False).agg(pm_day_weighted=('pm25','mean'))
 return daily,site,co.merge(day,on=['geom_county','year'],validate='one_to_one')
block_daily,block_sites,block=summaries('24-HR BLK AVG')
any_daily,any_sites,any24=summaries(None)
exact_daily,exact_sites,exact=summaries('24 HOUR')
comp=[]
for yr in [2023,2024]:
 sub=block[block.year.eq(yr)].merge(poverty,left_on='geom_county',right_on='county',validate='one_to_one')
 for frame,label,metric in [(sub,'24-HR BLK AVG; equal-site', 'pm_site_equal'),(sub,'24-HR BLK AVG; site-day weighted','pm_day_weighted')]:
  pr=pearsonr(frame.poverty_rate_pct,frame[metric]); sr=spearmanr(frame.poverty_rate_pct,frame[metric])
  comp.append({'year':yr,'metric':label,'n_counties':len(frame),'pearson_r':float(pr.statistic),'pearson_p':float(pr.pvalue),'spearman_rho':float(sr.statistic),'spearman_p':float(sr.pvalue)})
 for frame,label in [(any24,'both 24h types; equal-site'),(exact,'24 HOUR only; equal-site')]:
  q=frame[frame.year.eq(yr)].merge(poverty,left_on='geom_county',right_on='county',validate='one_to_one')
  if len(q)>=3:
   pr=pearsonr(q.poverty_rate_pct,q.pm_site_equal); sr=spearmanr(q.poverty_rate_pct,q.pm_site_equal)
   comp.append({'year':yr,'metric':label,'n_counties':len(q),'pearson_r':float(pr.statistic),'pearson_p':float(pr.pvalue),'spearman_rho':float(sr.statistic),'spearman_p':float(sr.pvalue)})
out=cf[['GEOID','county_fips_int','NAME']].rename(columns={'GEOID':'county_geoid','county_fips_int':'county_fips','NAME':'county_name'}).drop_duplicates('county_fips')
out=out.merge(poverty,on='county_fips',how='left',validate='one_to_one').merge(base,on='county_fips',how='left',validate='one_to_one')
for yr in [2023,2024]:
 for frame,tag in [(block,'block24'),(any24,'any24'),(exact,'exact24')]:
  q=frame[frame.year.eq(yr)].rename(columns={'geom_county':'county_fips','pm_site_equal':f'{tag}_site_equal_mean_ug_m3_{yr}','pm_day_weighted':f'{tag}_site_day_weighted_mean_ug_m3_{yr}','site_n':f'{tag}_sites_{yr}','site_days':f'{tag}_site_days_{yr}'})
  cols=['county_fips',f'{tag}_site_equal_mean_ug_m3_{yr}',f'{tag}_site_day_weighted_mean_ug_m3_{yr}',f'{tag}_sites_{yr}',f'{tag}_site_days_{yr}']
  out=out.merge(q[cols],on='county_fips',how='left',validate='one_to_one')
countcols=[z for z in out if z.startswith(('all_pm_','pm_1h_','pm_24hr_','county_code_mismatch_'))]
out[countcols]=out[countcols].fillna(0).astype(int)
out['monitor_coverage_any']=out[['all_pm_records_2023','all_pm_records_2024']].sum(axis=1).gt(0)
out['monitor_coverage_24hr_block_any']=out[['block24_sites_2023','block24_sites_2024']].sum(axis=1).fillna(0).gt(0)
out=out.sort_values('county_fips')
out.to_csv(w/'fl_evidence_coverage.csv',index=False)
state={'objective':'Assess whether Florida PM2.5 monitoring records and county socioeconomic estimates support a meaningful geographic comparison with poverty; deliver coverage CSV and inference assessment.','definitions':{'environmental':'Florida PM2.5 monitor records, local dates 2023-01-01 through 2024-12-31, labeled unit Micrograms/cubic meter (LC); sample durations include 1 HOUR, 24-HR BLK AVG and 24 HOUR.','socioeconomic':'Florida tract estimates aggregated to county by summing poverty counts and denominator; release vintage and uncertainty not supplied.','geography':'67 Florida county polygons in counties.geojson (EPSG:4326); monitor records assigned by point-within-polygon.','comparison':'Descriptive county correlation among 24-HR BLK AVG records, separately 2023 and 2024; within each site/day average POCs, calculate station annual means, average equally across station locations.'},'selected_method':'Audit schemas/time/units; spatially assign Florida monitor locations to county polygons; aggregate poverty numerator and denominator from tract estimates; summarize 24-hour block-average monitor data at station-day, station-year, county-year; correlate county poverty rates with monitor means only where covered; show duration/site-weight sensitivities.','required_inputs':[{'path':'pm25_daily.csv','provenance':'provided local input','observed':'278,056 rows total; 55,220 Florida rows; 2023-2024; three sample-duration types.'},{'path':'acs_fl.csv','provenance':'provided local input','observed':'5,160 tract rows, 67 Florida counties; no release date/MOE metadata; 110 missing median-income values.'},{'path':'counties.geojson','provenance':'provided local input','observed':'442 features total; 67 Florida polygons; EPSG:4326.'},{'path':'tracts_fl.gpkg','provenance':'provided local input','observed':'Tract polygons; EPSG:4326.'}],'verified_evidence':[{'artifact':'fl_evidence_coverage.csv','details':'67 county rows with poverty estimates, monitor counts, durations, annual station-equal mean summaries and coverage flags.'},{'checks':f'All {len(fl):,} Florida monitor rows matched one county polygon; {int(j.county_mismatch.sum())} records at one site (site 2002; county_fips field 97) geographically fell in Orange County polygon; {tract_overlap:,}/{len(acs):,} ACS tract GEOIDs match tract geometry; all tract below-poverty <= poverty universe <= population.'},{'comparison':comp}],'completed_operations':['Inspected schemas, row counts, nulls, dates, units, duration categories','Assigned monitoring points geographically and checked county-code disagreement','Aggregated county poverty counts / denominator-based poverty rates','Calculated annual site-equal county means, coverage counts, and descriptive comparisons/sensitivities','Wrote requested artifacts'], 'unresolved_assumptions':['No ACS vintage, published MOEs, suppression information or provider provenance; time alignment and statistical uncertainty cannot be assessed.','Fixed monitor means represent monitor locations/ambient conditions, not residential population-weighted exposure or individual exposure.','Averaging multiple POCs within station-days and equal weighting of station annual means are transparent summarization rules, not source-validated exposure estimators.','Primary PM measure is selected as the largest single 24-hour duration category, 24-HR BLK AVG; detailed method/protocol metadata absent.'],'validation_gates':['Spatial assignment complete and explicit; source county field discrepancy flagged.','Tract count estimates pass basic nonnegative and denominator bounds.','One-row-per-county output; missing PM metrics remain missing and record counts are zero.','Comparisons are descriptive; small n, spatial dependence and ecological limits stated.'],'next_action':'Validate CSV row/column integrity and write inference assessment.'}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('CSV shape/columns',out.shape,out.columns.tolist())
print('coverage overall',int(out.monitor_coverage_any.sum()),'block coverage',int(out.monitor_coverage_24hr_block_any.sum()))
print('Comparisons',json.dumps(comp,indent=2))
print('spatial counties',j.geom_county.nunique(),'source mismatch rows',int(j.county_mismatch.sum()),'mismatch locations',j.loc[j.county_mismatch,['site_num','latitude','longitude']].drop_duplicates().to_dict('records'))
print('dur rows',j.sample_duration.value_counts().to_dict(),'block sites-years',len(block_sites),'block county-years',len(block))