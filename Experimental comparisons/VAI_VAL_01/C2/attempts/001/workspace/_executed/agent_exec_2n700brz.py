import os, json, warnings
from pathlib import Path
import pandas as pd, numpy as np, geopandas as gpd
from scipy.stats import pearsonr, spearmanr
r=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
p=pd.read_csv(r/'pm25_daily.csv',parse_dates=['date_local'])
a=pd.read_csv(r/'acs_fl.csv')
c=gpd.read_file(r/'counties.geojson')
# Filter the target state; assign each monitor record using coordinates and county boundaries.
fl=p.loc[p.state_fips.eq(12)].copy()
cf=c.loc[c.STATEFP.astype(str).str.zfill(2).eq('12')].copy()
cf['county_fips_int']=cf.COUNTYFP.astype(int)
pts=gpd.GeoDataFrame(fl,geometry=gpd.points_from_xy(fl.longitude,fl.latitude),crs='EPSG:4326')
j=gpd.sjoin(pts,cf[['GEOID','county_fips_int','NAME','geometry']],how='left',predicate='within')
assert j.GEOID.notna().all()
assert not j.index.duplicated().any() # each point one county polygon
j['geom_county']=j.county_fips_int.astype(int)
j['county_mismatch']=(j.geom_county != j.county_fips)
# Census tracts checked against the provided tract geometry.
tg=gpd.read_file(r/'tracts_fl.gpkg',layer='tracts')
acs=a.loc[a.state.eq(12)].copy()
acs['GEOID_s']=acs.GEOID.astype('int64').astype(str).str.zfill(11)
tg['GEOID_s']=tg.GEOID.astype(str).str.zfill(11)
tract_overlap=set(acs.GEOID_s)&set(tg.GEOID_s)
# Aggregate poverty counts/denominators by county. Calculate rate from sums; don't average tract rates.
poverty=acs.groupby('county',as_index=False).agg(tract_count=('GEOID','size'),population_est=('total_population_est','sum'),poverty_universe_est=('poverty_universe_est','sum'),below_poverty_est=('below_poverty_est','sum'))
poverty['poverty_rate_pct']=100*poverty.below_poverty_est/poverty.poverty_universe_est
# County metadata metrics from every FL record (using location-assigned county).
base=[]
for year in (2023,2024):
 y=j[j.date_local.dt.year.eq(year)]
 for county, g in y.groupby('geom_county'):
  base.append({'county_fips':int(county),f'all_pm_records_{year}':len(g),f'all_pm_sites_{year}':g[['site_num','latitude','longitude']].drop_duplicates().shape[0],f'all_pm_dates_{year}':g.date_local.nunique(),f'pm_1h_records_{year}':int(g.sample_duration.eq('1 HOUR').sum()),f'pm_24hr_block_records_{year}':int(g.sample_duration.eq('24-HR BLK AVG').sum()),f'pm_24hr_records_{year}':int(g.sample_duration.eq('24 HOUR').sum()),f'county_code_mismatch_records_{year}':int(g.county_mismatch.sum())})
base=pd.DataFrame(base)
# build 24-HR annual site-mean summaries (within station/day average all POCs, then station-year mean, then county mean of stations).
def annual_site_summaries(dur=None):
 x=j[j.sample_duration.ne('1 HOUR')].copy() if dur is None else j[j.sample_duration.eq(dur)].copy()
 x['year']=x.date_local.dt.year
 # distinct monitor location; site_num plus coords is conservative unique-location identity
 keys=['geom_county','site_num','latitude','longitude','year','date_local']
 daily=x.groupby(keys,as_index=False).agg(pm25=('pm25_daily_mean','mean'),records=('pm25_daily_mean','size'))
 st=daily.groupby(['geom_county','site_num','latitude','longitude','year'],as_index=False).agg(site_mean=('pm25','mean'),site_days=('pm25','size'),records=('records','sum'),first_date=('date_local','min'),last_date=('date_local','max'))
 co=st.groupby(['geom_county','year'],as_index=False).agg(pm_site_equal=('site_mean','mean'),site_n=('site_num','size'),site_days=('site_days','sum'),daily_mean_site_day_weighted=('site_mean','size'))
 # A separate station-day weighted mean for sensitivity, from daily values (not POC rows).
 dmean=daily.groupby(['geom_county','year'],as_index=False).agg(pm_day_weighted=('pm25','mean'))
 co=co.merge(dmean,on=['geom_county','year'],validate='one_to_one')
 return daily,st,co
main_daily,main_sites,main=annual_site_summaries('24-HR BLK AVG')
all24_daily,all24_sites,all24=annual_site_summaries(None)
exact_daily,exact_sites,exact=annual_site_summaries('24 HOUR')
# comparisons/correlations on county-level matched rows per year; observational/descriptive only.
comp=[]
for yr in (2023,2024):
 sub=main[main.year.eq(yr)].merge(poverty,left_on='geom_county',right_on='county',validate='one_to_one')
 assert len(sub)==sub.geom_county.nunique()
 for metric,label in [('pm_site_equal','24-HR BLK AVG; equal-site annual means'),('pm_day_weighted','24-HR BLK AVG; site-day weighted'),]:
  pp=pearsonr(sub.poverty_rate_pct,sub[metric]); ss=spearmanr(sub.poverty_rate_pct,sub[metric])
  comp.append({'year':yr,'metric':label,'n_counties':len(sub),'pearson_r':float(pp.statistic),'pearson_p_descriptive':float(pp.pvalue),'spearman_rho':float(ss.statistic),'spearman_p_descriptive':float(ss.pvalue)})
 # alternate duration and all-24h sensitivity, site-equal annual mean
 for frame,label in [(all24,'both 24h types; equal-site'),(exact,'24 HOUR only; equal-site')]:
  q=frame[frame.year.eq(yr)].merge(poverty,left_on='geom_county',right_on='county',validate='one_to_one')
  if len(q)>=3:
   comp.append({'year':yr,'metric':label,'n_counties':len(q),'pearson_r':float(pearsonr(q.poverty_rate_pct,q.pm_site_equal).statistic),'pearson_p_descriptive':float(pearsonr(q.poverty_rate_pct,q.pm_site_equal).pvalue),'spearman_rho':float(spearmanr(q.poverty_rate_pct,q.pm_site_equal).statistic),'spearman_p_descriptive':float(spearmanr(q.poverty_rate_pct,q.pm_site_equal).pvalue)})
# CSV county master, county names from boundary file and poverty sums
out=cf[['GEOID','county_fips_int','NAME']].rename(columns={'GEOID':'county_geoid','county_fips_int':'county_fips','NAME':'county_name'}).drop_duplicates('county_fips')
out=out.merge(poverty,on='county_fips',how='left',validate='one_to_one')
out=out.merge(base,on='county_fips',how='left',validate='one_to_one')
# Annual PM summaries: retain null values when no monitoring in county/year.
for yr in (2023,2024):
 for frame,tag in [(main,'block24'),(all24,'any24'),(exact,'exact24')]:
  q=frame[frame.year.eq(yr)].copy().rename(columns={'geom_county':'county_fips','pm_site_equal':f'{tag}_site_equal_mean_ug_m3_{yr}','pm_day_weighted':f'{tag}_site_day_weighted_mean_ug_m3_{yr}','site_n':f'{tag}_sites_{yr}','site_days':f'{tag}_site_days_{yr}'})
  want=['county_fips',f'{tag}_site_equal_mean_ug_m3_{yr}',f'{tag}_site_day_weighted_mean_ug_m3_{yr}',f'{tag}_sites_{yr}',f'{tag}_site_days_{yr}']
  # For the individual 24h type, use the common column names generated by summary function.
  out=out.merge(q[want],on='county_fips',how='left',validate='one_to_one')
out=out.fillna({col:0 for col in out.columns if col.startswith(('all_pm_','pm_1h_','pm_24hr_','county_code_mismatch_'))})
# Safe integer types for count fields
for col in out.columns:
 if col.endswith(('_2023','_2024')) and any(t in col for t in ['records','sites','dates','site_days']): out[col]=out[col].astype(int)
out['monitor_coverage_any']=out['all_pm_records_2023'].gt(0)|out['all_pm_records_2024'].gt(0)
out['monitor_coverage_24hr_block_any']=out[['block24_sites_2023','block24_sites_2024']].sum(axis=1).gt(0)
out=out.sort_values('county_fips')
out.to_csv(w/'fl_evidence_coverage.csv',index=False)
# Write completed task record
state={'objective':'Assess whether Florida PM2.5 monitoring records and county socioeconomic estimates support a meaningful geographic comparison with poverty; deliver coverage CSV and inference assessment.','definitions':{'environmental':'Florida PM2.5 monitor records, local dates 2023-01-01 through 2024-12-31, concentration unit labeled Micrograms/cubic meter (LC); duration categories include 1 HOUR, 24-HR BLK AVG, 24 HOUR.','socioeconomic':'Florida tract estimates in acs_fl.csv aggregated to county using sums of below_poverty_est / poverty_universe_est; source vintage/uncertainty absent.','geography':'67 county polygons in counties.geojson (EPSG:4326); monitoring point coordinates assigned by within predicate.','comparison':'Descriptive county-level association among counties with 24-HR BLK AVG coverage, separately for 2023 and 2024; annual site means averaged equally across station locations.'},'selected_method':'Spatially assign FL monitor coordinates to counties; count coverage; aggregate tract poverty numerator/denominator by county; use 24-HR BLK AVG daily station-day averages (mean across POCs), station-year means and equal-site county annual mean; report descriptive Pearson/Spearman and sensitivities.','required_inputs':[{'path':'pm25_daily.csv','provided local','observed':'278,056 total rows; 55,220 Florida rows; 2023-2024; all concentration unit labels agree; durations mixed.'},{'path':'acs_fl.csv','provided local','observed':'5,160 Florida tract rows across 67 counties; no explicit release period/MOE; 110 missing median-income values.'},{'path':'counties.geojson','provided local','observed':'442 features overall; 67 FL county polygons; EPSG:4326.'},{'path':'tracts_fl.gpkg','provided local','observed':'tract polygons; EPSG:4326; used to check GEOID coverage.'}],'verified_evidence':[{'artifact':'fl_evidence_coverage.csv','details':'67 rows, one per FL county; county estimates and monitor coverage/annual summaries.'},{'checks':'All Florida monitoring points matched one county polygon; 1 monitor site (county_fips=97 record field) spatially falls in Orange County, causing 80 record-level county-code mismatches; 5,160/5,160 ACS GEOIDs overlap tract layer.'},{'comparison':comp}],'completed_operations':['Input schemas/counts/nulls/date/unit/duration inspected','Spatial point-in-polygon assignment and source county-code discrepancy audit','County poverty counts summed and denominator-based percentages calculated','Annual 24-hour monitoring coverage and station-weighted comparisons calculated','Generated deliverables'], 'unresolved_assumptions':['No ACS vintage, survey confidence interval/MOE, suppression notes or provider metadata supplied; contemporaneity/precision cannot be evaluated.','A county mean from fixed-site monitors is ambient monitor concentration, not residential population-weighted or individual exposure.','Site-day averaging across multiple POCs treats collocated monitor POCs equally; station network representativeness is unknown.','Use of 24-HR BLK AVG as the primary compatible measure follows its duration label; detailed measurement method is not documented.'],'validation_gates':['All coordinates matched one polygon; GIS point assignment is spatially explicit.','ACS numerator <= universe and universe <= population for all tracts; county rate denominator-based.','ACS tract ids matched polygons; one-row-per-county output; missing monitor summaries left null, counts zero.','Correlations are descriptive with small n and spatial dependence; no causal or person-level inference.'],'next_action':'Review computed metrics, CSV schema and final report; distinguish observed facts and limitations.'}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('CSV',out.shape,'cols',out.columns.tolist())
print('county coverage blocks',out.monitor_coverage_24hr_block_any.sum(),'all records',out.monitor_coverage_any.sum())
print('Comparisons',json.dumps(comp,indent=2))
print('PM county assignment unique counties',j.geom_county.nunique(),'source county mismatches',int(j.county_mismatch.sum()),'sites mismatch',j.loc[j.county_mismatch,['site_num','latitude','longitude']].drop_duplicates().to_dict('records'))
print('rows/block 24hr',len(j[j.sample_duration.eq('24-HR BLK AVG')]),'site years',len(main_sites),'county years',len(main),'all24 rows',len(j[j.sample_duration.ne('1 HOUR')]))
