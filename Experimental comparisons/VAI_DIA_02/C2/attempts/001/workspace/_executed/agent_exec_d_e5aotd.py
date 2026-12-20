import pandas as pd, numpy as np, os, pathlib, json
from datetime import datetime
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); work=pathlib.Path(os.environ['AGENT_WORKSPACE'])
src=root/'pm25_daily.csv'; raw=pd.read_csv(src, dtype={'date_local':'string','units':'string','sample_duration':'string'})
df=raw.copy(); df['date']=pd.to_datetime(df.date_local, errors='coerce'); df['year']=df.date.dt.year
pa=df.loc[df.state_fips.eq(42)].copy()
# Ensure target period; no other PA years expected
pa=pa.loc[pa.year.isin([2023,2024])].copy()
# Site/monitor identifiers retained as source labels; duration strata are never pooled.
rows=[]
for dur,g in pa.groupby('sample_duration', sort=True):
    year_stats={}
    for y in [2023,2024]:
        z=g[g.year.eq(y)]
        sites=z[['county_fips','site_num']].drop_duplicates().shape[0]
        monitors=z[['county_fips','site_num','poc']].drop_duplicates().shape[0]
        site_days=z[['county_fips','site_num','poc','date_local']].drop_duplicates().shape[0]
        year_stats[y]={
            'records':len(z),'mean':z.pm25_daily_mean.mean(),'median':z.pm25_daily_mean.median(),
            'p95':z.pm25_daily_mean.quantile(.95),'max':z.pm25_daily_mean.max(),
            'min':z.pm25_daily_mean.min(),'sd':z.pm25_daily_mean.std(ddof=1),
            'distinct_dates':z.date_local.nunique(),'physical_sites':sites,'site_poc':monitors,
            'site_poc_days':site_days,'mean_observation_count':z.observation_count.mean(),
            'gt100':int((z.pm25_daily_mean>100).sum()),'gt35':int((z.pm25_daily_mean>35).sum()),
            'n_months':z.date.dt.month.nunique()}
    # Matched site/POC channel panel: equal-weight each matched label's annual record mean
    keys=['county_fips','site_num','poc']
    sm=g.groupby(['year']+keys).pm25_daily_mean.agg(['mean','count']).reset_index()
    means=sm.pivot(index=keys,columns='year',values='mean').dropna(subset=[2023,2024])
    counts=sm.pivot(index=keys,columns='year',values='count').dropna(subset=[2023,2024])
    site_delta=means[2024]-means[2023]
    record_delta=year_stats[2024]['mean']-year_stats[2023]['mean']
    pct=100*record_delta/year_stats[2023]['mean'] if year_stats[2023]['mean'] else np.nan
    rows.append({
        'sample_duration':dur,'units':g.units.iloc[0],
        'records_2023':year_stats[2023]['records'],'records_2024':year_stats[2024]['records'],
        'record_change_pct':100*(year_stats[2024]['records']/year_stats[2023]['records']-1),
        'site_poc_days_2023':year_stats[2023]['site_poc_days'],'site_poc_days_2024':year_stats[2024]['site_poc_days'],
        'dates_with_records_2023':year_stats[2023]['distinct_dates'],'dates_with_records_2024':year_stats[2024]['distinct_dates'],
        'physical_sites_2023':year_stats[2023]['physical_sites'],'physical_sites_2024':year_stats[2024]['physical_sites'],
        'site_poc_2023':year_stats[2023]['site_poc'],'site_poc_2024':year_stats[2024]['site_poc'],
        'mean_observation_count_2023':year_stats[2023]['mean_observation_count'],'mean_observation_count_2024':year_stats[2024]['mean_observation_count'],
        'mean_2023':year_stats[2023]['mean'],'mean_2024':year_stats[2024]['mean'],
        'mean_difference_2024_minus_2023':record_delta,'mean_change_pct':pct,
        'median_2023':year_stats[2023]['median'],'median_2024':year_stats[2024]['median'],
        'median_difference_2024_minus_2023':year_stats[2024]['median']-year_stats[2023]['median'],
        'p95_2023':year_stats[2023]['p95'],'p95_2024':year_stats[2024]['p95'],
        'max_2023':year_stats[2023]['max'],'max_2024':year_stats[2024]['max'],
        'records_gt100_2023':year_stats[2023]['gt100'],'records_gt100_2024':year_stats[2024]['gt100'],
        'common_site_poc_n':len(means),
        'matched_site_mean_2023_equal_weight':means[2023].mean() if len(means) else np.nan,
        'matched_site_mean_2024_equal_weight':means[2024].mean() if len(means) else np.nan,
        'matched_site_mean_difference':site_delta.mean() if len(means) else np.nan,
        'matched_site_median_difference':site_delta.median() if len(means) else np.nan,
        'matched_sites_lower_2024_n':int((site_delta<0).sum()),
        'matched_sites_higher_2024_n':int((site_delta>0).sum()),
        'matched_site_mean_records_per_year_2023':counts[2023].mean() if len(means) else np.nan,
        'matched_site_mean_records_per_year_2024':counts[2024].mean() if len(means) else np.nan,
        'analysis_note':'All-record summaries weight each recorded row equally; matched panel equal-weights site/POC annual means. Duration strata are separate.'
    })
out=pd.DataFrame(rows).sort_values('sample_duration')
out_path=work/'pa_pm25_review.csv'; out.to_csv(out_path,index=False,float_format='%.6f')
# diagnostic counts, paired duplicate-like representation
wide=pa.loc[pa.sample_duration.isin(['1 HOUR','24-HR BLK AVG'])].pivot(index=['county_fips','site_num','poc','date_local'],columns='sample_duration',values='pm25_daily_mean').dropna()
diff=(wide['1 HOUR']-wide['24-HR BLK AVG']).abs()
# Monthly counts (duration x year)
monthly=pa.groupby(['sample_duration','year',pa.date.dt.month.rename('month')]).size().unstack('year',fill_value=0)
# Validation details
validation={
 'input_rows':len(raw),'input_state_fips':sorted(raw.state_fips.unique().tolist()),
 'input_year_counts':{str(int(k)):int(v) for k,v in df.year.value_counts().sort_index().items()},
 'PA_rows_2023_2024':len(pa),'PA_rows_by_duration_year':{f'{dur}|{int(y)}':int(n) for (dur,y),n in pa.groupby(['sample_duration','year']).size().items()},
 'all_fields_non_null':bool(pa.notna().all().all()),'single_unit':pa.units.nunique()==1,
 'duration_labels':sorted(pa.sample_duration.unique().tolist()),
 'duplicate_site_poc_date_duration_keys':int(pa.duplicated(['county_fips','site_num','poc','date_local','sample_duration']).sum()),
 'site_day_pairs_1hr_and_block_avg':len(wide),'paired_abs_difference_max':float(diff.max()),
 'paired_abs_difference_le_0_1_n':int((diff<=.1).sum()),
 'date_min':str(pa.date.min().date()),'date_max':str(pa.date.max().date()),
 'csv_rows':len(out),'csv_file':str(out_path.name)
}
# Emit task state factual record
state={
 'objective':'Assess reliability of comparing recorded Pennsylvania PM2.5 measurements in 2023 versus 2024; deliver pa_pm25_review.csv and pm25_assessment.md.',
 'definitions':{'geography':'state_fips == 42 (Pennsylvania), based on input code; no boundary file/source dictionary supplied.', 'period':'date_local calendar year 2023 versus 2024.', 'measure':'pm25_daily_mean as recorded; unit label preserved exactly as Micrograms/cubic meter (LC).', 'support':'source rows indexed by site/county, POC, date, and sample_duration; duration categories handled separately; no site-area/population inference.'},
 'selected_method':'Schema inspection; filter to PA and 2023/2024; report row-weighted summaries separately by duration and an equal-weight matched site/POC annual-mean panel; inspect coverage, repeated duration representations and extreme values. No interpolation or regulatory design value.',
 'required_inputs':[{'path':'input/pm25_daily.csv','date_range':'2023-01-01 through 2024-12-31','units':'Micrograms/cubic meter (LC), as recorded','provenance':'not stated in supplied file','schema':list(raw.columns)}],
 'verified_evidence':validation,
 'artifacts':[str(out_path.name)],
 'completed_operations':['Inspected schema, nulls, units, date range, state codes and duration codes.','Filtered Pennsylvania records; summarized each duration category without pooling.','Calculated raw-record annual statistics and matched site/POC panel.','Audited duplicate keys, record counts, monthly availability, high values, and near-identical 1 HOUR / 24-HR BLK AVG pairs.'],
 'unresolved_assumptions':['Source provenance, parameter/method codes, quality/exception qualifiers, data completeness rules, interval/time-zone semantics, and monitor history unavailable.','No external validation or authoritative data dictionary/standard inspected due offline-only evidence policy.','Matched site/POC does not establish unchanged instrument, sampling method, or representative coverage.'],
 'validation_gates':{'reconcile_rows':bool(len(pa)==sum(validation['PA_rows_by_duration_year'].values())), 'no_duplicate_duration_keys':validation['duplicate_site_poc_date_duration_keys']==0,'all_values_nonnull':validation['all_fields_non_null'],'duration_strata_retained':out.sample_duration.nunique()==3,'csv_written':out_path.exists()},
 'next_action':'Write assessment narrative with descriptive, conditional conclusion; state material comparability limitations and no regulatory inference.'
}
(work/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('CSV',out_path,'rows',len(out)); print(out[['sample_duration','records_2023','records_2024','mean_2023','mean_2024','mean_difference_2024_minus_2023','median_2023','median_2024','common_site_poc_n','matched_site_mean_difference']].to_string(index=False))
print('DIAG',json.dumps(validation,indent=2)); print('monthly\n',monthly.to_string())
