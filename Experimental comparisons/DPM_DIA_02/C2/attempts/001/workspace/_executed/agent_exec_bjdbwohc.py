import os, json, hashlib, platform
from pathlib import Path
import pandas as pd
root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE']); src=root/'pm25_daily.csv'; dest=out/'pm25_key_audit.csv'
df=pd.read_csv(src); df.insert(0,'source_row_id',range(len(df)))
pa=df.loc[df.state_fips.eq(42)].copy(); raw_cols=list(df.columns[1:]); key=['state_fips','county_fips','site_num','poc','date_local']; sd=['state_fips','county_fips','site_num','date_local']
pa['source_row_exact_duplicate']=pa.duplicated(subset=raw_cols,keep=False)
g=pa.groupby(key,dropna=False,sort=False)
pa['key_group_source_row_count']=g['source_row_id'].transform('size').astype('int64')
pa['key_group_source_row_ids']=g['source_row_id'].transform(lambda x:'|'.join(map(str,sorted(x))))
pa['key_group_duration_values']=g['sample_duration'].transform(lambda x:'|'.join(sorted(x.astype(str).unique())))
pa['key_group_observation_count_values']=g['observation_count'].transform(lambda x:'|'.join(map(str,sorted(x.unique()))))
sdg=pa.groupby(sd,dropna=False,sort=False)
pa['site_day_source_row_count']=sdg['source_row_id'].transform('size').astype('int64')
pa['site_day_distinct_poc_count']=sdg['poc'].transform('nunique').astype('int64')
key_day=pa[key].drop_duplicates().groupby(sd).size().rename('site_day_distinct_key_count').reset_index()
pa=pa.merge(key_day,on=sd,how='left',sort=False,validate='many_to_one').sort_values('source_row_id',kind='stable')
pa['identity_assessment']=pa.key_group_source_row_count.map({1:'unique_in_available_key_fields',2:'same_site_poc_day_multiple_reporting_supports_review'}).fillna('multiple_rows_same_key_review')
pa['automatic_removal']=False
# Place audit fields in readable order after source columns.
audit=['source_row_id','source_row_exact_duplicate','key_group_source_row_count','key_group_source_row_ids','key_group_duration_values','key_group_observation_count_values','site_day_source_row_count','site_day_distinct_poc_count','site_day_distinct_key_count','identity_assessment','automatic_removal']
ordered=raw_cols+audit
pa[ordered].to_csv(dest,index=False)
# Round-trip validation
r=pd.read_csv(dest)
assert len(r)==91805 and r.source_row_id.is_unique
assert r.source_row_id.tolist()==df.loc[df.state_fips.eq(42),'source_row_id'].tolist()
assert r.source_row_exact_duplicate.sum()==0 and not r.automatic_removal.any()
assert int((r.key_group_source_row_count==1).sum())==5507
assert int((r.key_group_source_row_count==2).sum())==86298
assert r[['state_fips','county_fips','site_num','date_local']].drop_duplicates().shape[0]==32537
assert r[['state_fips','county_fips','site_num']].drop_duplicates().shape[0]==50
assert r.date_local.min()=='2023-01-01' and r.date_local.max()=='2024-12-31'
source_hash=hashlib.sha256(src.read_bytes()).hexdigest()
audit_hash=hashlib.sha256(dest.read_bytes()).hexdigest()
# Record task status/audit details
state={
 'objective':'Prepare Pennsylvania PM2.5 source-row inventory keyed to monitoring location/day and assess source-observation identity; flag, do not delete ambiguous records.',
 'definitions':{'Pennsylvania_filter':'state_fips == 42','monitoring_location':['state_fips','county_fips','site_num'],'location_day_key':['state_fips','county_fips','site_num','date_local'],'working_source_observation_key':['state_fips','county_fips','site_num','poc','date_local'],'exact_copy':'identical across every supplied source data field (excluding generated source_row_id)','near_or_key_collision':'same working key but source fields differ; candidate/review only'},
 'method':'Read full CSV; assign stable zero-based physical data-row source_row_id before filtering; retain all PA rows and original columns; compute exact-row repetition and grouped-key/location-day diagnostics; write auditable row-level CSV; round-trip assertions.',
 'inputs':[{'path':str(src),'rows':int(len(df)),'columns':raw_cols,'sha256':source_hash,'date_field':'date_local (local date string; no timezone field)','value_units':'Micrograms/cubic meter (LC)','provenance':'local assigned input'}],
 'artifact':{'path':str(dest),'rows':int(len(r)),'sha256':audit_hash,'csv_row_grain':'one row per Pennsylvania source row, with key-group and location-day counts'},
 'verified_evidence':{'PA_source_rows':91805,'monitoring_locations':50,'location_day_combinations':32537,'date_range':['2023-01-01','2024-12-31'],'distinct_location_POC_day_keys':48656,'working_key_group_size_1':5507,'working_key_groups_size_2':43149,'source_rows_in_size_2_groups':86298,'exact_full_source_row_duplicates':0,'size_2_group_duration_supports':'1 HOUR and 24-HR BLK AVG in every group','size_2_groups_different_numeric_results':41251,'size_2_groups_same_numeric_result':1898,'null_input_fields_in_PA':0,'coordinate_unique_per_monitor_location':True},
 'completed_operations':['Filtered FIPS 42 after stable source-row indexing.','Audited source-row equality across all provided source fields.','Grouped by station identity + POC + date; included duration and observation_count as diagnostic fields, not identity collapse criteria.','Annotated each row with location-day source count, distinct POC/key count, group member source IDs, and conservative identity status.','CSV read-back, row-order/unique-ID, row-count, and status validations passed.'],
 'unresolved_assumptions':['No data dictionary, sample event ID, source-system submission ID, method/QC fields, time zone, station history, or independent replicate metadata supplied.','Same station/POC/date with both duration supports may be parallel reporting representations of the same day or distinct products; semantics not proven.','The working key is an audit key, not authoritative proof of observation identity. No rows removed and no single daily estimate selected.'],
 'validation_gates':{'row_count_reconciles':True,'source_row_id_unique_and_stable':True,'all_PA_source_rows_retained':True,'exact_duplicate_check':True,'coordinate_conflicts_at_location':0,'CRS_or_spatial_distance_matching':'not applicable to identity audit; source gives numeric coordinates but no CRS field','scientific_adjudication':'not available; keep candidate groups for review'},
 'next_action':'Consult source metadata/QA plan to determine whether 1 HOUR and 24-HR BLK AVG are alternative representations or distinct reporting products before choosing a single daily analytical series.'
}
(out/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(json.dumps({'audit_path':str(dest),'audit_bytes':dest.stat().st_size,'audit_rows':len(r),'columns':list(r.columns),'source_sha256':source_hash,'audit_sha256':audit_hash,'task_state':str(out/'skill_task_state.json')},indent=2))