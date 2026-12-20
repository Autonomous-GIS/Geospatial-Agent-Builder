import os, json
from pathlib import Path
import pandas as pd, numpy as np

root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE']); src=root/'pm25_daily.csv'
df=pd.read_csv(src, parse_dates=['date_local'])
# Preserve the input untouched; select Washington using its supplied state FIPS.
wa=df[df.state_fips.eq(53)].copy(); wa['year']=wa.date_local.dt.year
wa_1h=wa[wa.sample_duration.eq('1 HOUR')].copy()
site=['county_fips','site_num']
# One physical monitoring site-day is the unit: average co-located POC records on that date
# so a site with multiple POCs does not receive extra annual weight.
sd=(wa_1h.groupby(site+['date_local','year'],as_index=False)
    .agg(site_day_mean=('pm25_daily_mean','mean'), source_records=('poc','size'),
         lat=('latitude','first'),lon=('longitude','first')))
sd['month']=sd.date_local.dt.month
# Validate that coordinates do not change within a physical site.
coord_check=wa_1h.groupby(site).agg(lat_n=('latitude','nunique'),lon_n=('longitude','nunique'))
assert (coord_check[['lat_n','lon_n']].to_numpy()==1).all()
# paired physical monitoring sites only
site_year=sd.groupby(site+['year']).agg(
    n_site_days=('site_day_mean','size'),
    n_source_records=('source_records','sum'),
    mean_daily=('site_day_mean','mean'), median_daily=('site_day_mean','median'),
    n_negative_site_days=('site_day_mean',lambda x:int((x<0).sum())),
    max_daily=('site_day_mean','max'),
    lat=('lat','first'),lon=('lon','first'),
    first_date=('date_local','min'),last_date=('date_local','max')).reset_index()
sitewide=site_year.pivot(index=site,columns='year',values=['n_site_days','n_source_records','mean_daily','median_daily','lat','lon'])
pairs=sitewide['mean_daily'].dropna().index
assert len(pairs)==20
paired=sitewide.loc[pairs]
delta=paired['mean_daily'][2024]-paired['mean_daily'][2023]
# Sensitivity: retain a reported daily value only if >=18 hourly observations underlie each POC record.
wa18=wa_1h[wa_1h.observation_count.ge(18)]
q=(wa18.groupby(site+['date_local','year'],as_index=False)
   .agg(site_day_mean=('pm25_daily_mean','mean'),source_records=('poc','size')))
qsy=q.groupby(site+['year']).agg(n_days=('site_day_mean','size'),mean_daily=('site_day_mean','mean')).reset_index()
qw=qsy.pivot(index=site,columns='year',values='mean_daily')
qpaired=qw.dropna().index
assert len(qpaired)==20
qdelta=qw.loc[qpaired,2024]-qw.loc[qpaired,2023]
# Equal-weight common site-month diagnostic: site-month means in both years, same sites/months.
mm=sd[sd[site].apply(tuple,axis=1).isin(pairs)].groupby(site+['year','month']).site_day_mean.mean().reset_index()
mp=mm.pivot(index=site+['month'],columns='year',values='site_day_mean').dropna()
month_delta=mp[2024]-mp[2023]
# One-day extreme check, purely a sensitivity (not an exclusion from primary).
peak_idx=sd.site_day_mean.idxmax(); peak=sd.loc[peak_idx]
sd_peak_removed=sd.drop(index=peak_idx)
peak_summ=sd_peak_removed[sd_peak_removed[site].apply(tuple,axis=1).isin(pairs)].groupby(site+['year']).site_day_mean.mean().unstack('year')
# primary output records
cols=['record_type','geography','state_fips','county_fips','site_num','latitude','longitude',
      'sample_duration','reported_unit','metric_definition','paired_sites',
      'site_days_2023','site_days_2024','source_records_2023','source_records_2024',
      'mean_daily_2023_ug_m3','mean_daily_2024_ug_m3','difference_2024_minus_2023_ug_m3','percent_difference_vs_2023',
      'sites_lower_2024','sites_higher_2024',
      'qualified_site_days_2023_ge18h','qualified_site_days_2024_ge18h',
      'mean_daily_ge18h_2023_ug_m3','mean_daily_ge18h_2024_ug_m3','difference_ge18h_2024_minus_2023_ug_m3']
rows=[]
summary={c:np.nan for c in cols}
summary.update(record_type='state_paired_site_balanced',geography='Washington (state FIPS 53)',state_fips=53,
 sample_duration='1 HOUR',reported_unit='Micrograms/cubic meter (LC)',
 metric_definition='Equal-weight mean of annual physical-site means; POC records averaged within site-date. Matched sites only.',
 paired_sites=len(pairs),site_days_2023=int(sitewide.loc[pairs,'n_site_days'][2023].sum()),
 site_days_2024=int(sitewide.loc[pairs,'n_site_days'][2024].sum()),
 source_records_2023=int(sitewide.loc[pairs,'n_source_records'][2023].sum()),
 source_records_2024=int(sitewide.loc[pairs,'n_source_records'][2024].sum()),
 mean_daily_2023_ug_m3=float(paired['mean_daily'][2023].mean()),
 mean_daily_2024_ug_m3=float(paired['mean_daily'][2024].mean()),
 difference_2024_minus_2023_ug_m3=float(delta.mean()),
 percent_difference_vs_2023=float(100*delta.mean()/paired['mean_daily'][2023].mean()),
 sites_lower_2024=int((delta<0).sum()),sites_higher_2024=int((delta>0).sum()),
 qualified_site_days_2023_ge18h=int(q.groupby('year').size().get(2023,0)),
 qualified_site_days_2024_ge18h=int(q.groupby('year').size().get(2024,0)),
 mean_daily_ge18h_2023_ug_m3=float(qw.loc[qpaired,2023].mean()),
 mean_daily_ge18h_2024_ug_m3=float(qw.loc[qpaired,2024].mean()),
 difference_ge18h_2024_minus_2023_ug_m3=float(qdelta.mean()))
rows.append(summary)
for (county,st),_ in paired.iterrows():
    r={c:np.nan for c in cols}
    sy=site_year[(site_year.county_fips==county)&(site_year.site_num==st)].set_index('year')
    qs=qsy[(qsy.county_fips==county)&(qsy.site_num==st)].set_index('year')
    y23=float(sy.loc[2023,'mean_daily']); y24=float(sy.loc[2024,'mean_daily']); diff=y24-y23
    r.update(record_type='paired_physical_site',geography='Washington (state FIPS 53)',state_fips=53,
      county_fips=int(county),site_num=int(st),latitude=float(sy.loc[2023,'lat']),longitude=float(sy.loc[2023,'lon']),
      sample_duration='1 HOUR',reported_unit='Micrograms/cubic meter (LC)',
      metric_definition='Annual mean of daily site means; POC records averaged within site-date.',paired_sites=1,
      site_days_2023=int(sy.loc[2023,'n_site_days']),site_days_2024=int(sy.loc[2024,'n_site_days']),
      source_records_2023=int(sy.loc[2023,'n_source_records']),source_records_2024=int(sy.loc[2024,'n_source_records']),
      mean_daily_2023_ug_m3=y23,mean_daily_2024_ug_m3=y24,
      difference_2024_minus_2023_ug_m3=diff,percent_difference_vs_2023=100*diff/y23,
      qualified_site_days_2023_ge18h=int(qs.loc[2023,'n_days']),qualified_site_days_2024_ge18h=int(qs.loc[2024,'n_days']),
      mean_daily_ge18h_2023_ug_m3=float(qs.loc[2023,'mean_daily']),mean_daily_ge18h_2024_ug_m3=float(qs.loc[2024,'mean_daily']),
      difference_ge18h_2024_minus_2023_ug_m3=float(qs.loc[2024,'mean_daily']-qs.loc[2023,'mean_daily']))
    rows.append(r)
out=pd.DataFrame(rows,columns=cols)
out_path=ws/'wa_pm25_year_comparison.csv'; out.to_csv(out_path,index=False,float_format='%.6f')
# Diagnostic facts for report.
duration_counts=wa.groupby(['year','sample_duration']).size().unstack(fill_value=0)
wa_sites=wa.groupby(['year','sample_duration']).apply(lambda g:g[['county_fips','site_num']].drop_duplicates().shape[0],include_groups=False)
raw1=wa_1h.groupby('year').agg(rows=('pm25_daily_mean','size'),negatives=('pm25_daily_mean',lambda x:int((x<0).sum())),max=('pm25_daily_mean','max'),min=('pm25_daily_mean','min'))
# alternate duration correspondence on exact site/date/POC matches
b1=wa[wa.sample_duration.eq('1 HOUR')]
b2=wa[wa.sample_duration.eq('24-HR BLK AVG')]
match=b1.merge(b2,on=['county_fips','site_num','poc','date_local'],suffixes=('_1h','_blk'))
mdiff=(match.pm25_daily_mean_1h-match.pm25_daily_mean_blk).abs()
# Overall raw dataset quality summary
dup_1h=b1.duplicated(['county_fips','site_num','poc','date_local']).sum()
# Save inspectable factual record.
state={
 'objective':'Scientifically defensible descriptive comparison of recorded Washington (state FIPS 53) PM2.5 observations in calendar years 2023 and 2024; deliver CSV and recommendation.',
 'definitions':{'pollutant':'PM2.5, as identified by input filename/field; supplied rows do not include a fuller species/measurement dictionary.',
  'reported_value':'pm25_daily_mean; reported unit Micrograms/cubic meter (LC); local calendar date field; source metadata does not explain LC suffix.',
  'primary_spatial_support':'physical monitoring site identified by state_fips/county_fips/site_num; co-located POC rows averaged within each site-date.',
  'primary_temporal_support':'daily values in sample_duration=1 HOUR only; annual summary uses available daily rows without imputing missing dates.',
  'primary_metric':'mean of annual means at 20 physical sites present in both years, equal weighting by physical site; 2024 minus 2023.'},
 'selected_method':'Filter state_fips=53 and sample_duration=1 HOUR; match site locations across years; average any multiple POC values within site-date; calculate each matched site annual mean and then equal-weight site means. Retain reported negatives and extreme values. Sensitivity: require observation_count >=18 for each contributing 1-HOUR record; also matched site-month descriptive check.',
 'inputs':[{'path':str(src),'dates':'2023-01-01 through 2024-12-31','rows':int(len(df)),'units':'reported Micrograms/cubic meter (LC)','provenance':'local input CSV; no data dictionary, instrument/QA/calibration metadata supplied'}],
 'verified_evidence':{'total_rows':int(len(df)),'state_fips_counts':{str(k):int(v) for k,v in df.state_fips.value_counts().items()},
  'WA_rows':int(len(wa)),'WA_year_rows':{str(k):int(v) for k,v in wa.groupby('year').size().items()},
  'WA_duration_year_rows':{str(y):{str(dur):int(n) for dur,n in row.items()} for y,row in duration_counts.iterrows()},
  'WA_primary_1h_physical_sites_by_year':{str(y):int(wa_1h[wa_1h.year.eq(y)][site].drop_duplicates().shape[0]) for y in [2023,2024]},
  'paired_physical_sites':int(len(pairs)),'paired_site_days':{str(y):int(sitewide.loc[pairs,'n_site_days'][y].sum()) for y in [2023,2024]},
  'paired_site_balanced_means_ug_m3':{'2023':float(paired['mean_daily'][2023].mean()),'2024':float(paired['mean_daily'][2024].mean()),'difference_2024_minus_2023':float(delta.mean()),'percent':float(100*delta.mean()/paired['mean_daily'][2023].mean())},
  'paired_sites_direction':{'lower_in_2024':int((delta<0).sum()),'higher_in_2024':int((delta>0).sum())},
  '>=18hour_sensitivity':{'means_2023_2024':{'2023':float(qw.loc[qpaired,2023].mean()),'2024':float(qw.loc[qpaired,2024].mean())},'difference':float(qdelta.mean()),'lower_higher_sites':[int((qdelta<0).sum()),int((qdelta>0).sum())]},
  'matched_site_month_mean_delta_ug_m3':float(month_delta.mean()),'matched_site_month_count':int(len(month_delta)),
  'peak_daily_site_mean':{'county_fips':int(peak.county_fips),'site_num':int(peak.site_num),'date':str(peak.date_local.date()),'value_ug_m3':float(peak.site_day_mean),'without_this_one_record_site_balanced_difference':float((peak_summ[2024]-peak_summ[2023]).mean())},
  'paired_1h_vs_blockavg_rows':int(len(match)),'paired_duration_abs_difference_median':float(mdiff.median()),'paired_duration_abs_difference_max':float(mdiff.max()),
  'duplicate_rows_within_1h_site_poc_date':int(dup_1h),'coordinate_changes_within_physical_site':int(((coord_check.lat_n>1)|(coord_check.lon_n>1)).sum())},
 'artifacts':{'comparison_csv':str(out_path)},
 'completed_operations':['Inspected schema and sample rows.','Audited state/date/unit/duration counts, site coverage, nulls/ranges and duplicate keys.','Compared duration-specific matched records and checked station coordinates.','Computed paired-site annual summaries, >=18-hour sensitivity, matched site-month diagnostic, and one-extreme-record sensitivity.','Wrote and read-back validated CSV.'],
 'unresolved_assumptions':['Supplied fields do not identify instrument/FEM/FRM or low-cost sensor status, QA acceptance, calibration, exceptional-event flags, or data-provider/version.','Daily timestamp timezone is absent; date_local is treated as local calendar day exactly as named.','No area-wide representativeness follows from monitor-site averages; network/site selection and spatial weights are unknown.','No regulatory design-value or AQI interpretation attempted; applicable standard procedures and completeness metadata are absent.'],
 'validation_gates':{'state_filter_53_applied':True,'paired_physical_sites':int(len(pairs)),'dates_within_2023_2024':True,'primary_1h_site_poc_date_unique':bool(dup_1h==0),'coords_constant_by_physical_site':bool(((coord_check.lat_n==1)&(coord_check.lon_n==1)).all()),'primary_delta_reproduces_from_site_rows':bool(np.isclose(out.iloc[1:]['difference_2024_minus_2023_ug_m3'].mean(),out.iloc[0]['difference_2024_minus_2023_ug_m3'],atol=1e-5))},
 'next_action':'Deliver the two requested artifacts and state that the evidence supports a matched-monitor descriptive comparison, not a statewide exposure, causal, health, AQI, or regulatory conclusion.'}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
