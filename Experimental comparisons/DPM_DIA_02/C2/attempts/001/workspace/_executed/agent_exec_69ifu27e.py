import os, json, hashlib, platform
from pathlib import Path
import pandas as pd
root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE']); out.mkdir(parents=True,exist_ok=True)
src=root/'pm25_daily.csv'
df=pd.read_csv(src)
df.insert(0,'source_row_id',range(len(df))) # 0-based data-row position; header excluded
pa=df.loc[df['state_fips'].eq(42)].copy()
key=['state_fips','county_fips','site_num','poc','date_local']
# Full-row equality over input columns only (not generated row ID)
raw_cols=list(df.columns[1:])
pa['source_row_exact_duplicate']=pa.duplicated(subset=raw_cols,keep=False)
# Key-group metrics; nulls are absent in the PA source fields, confirmed separately.
g=pa.groupby(key,dropna=False,sort=False)
pa['key_group_source_row_count']=g['source_row_id'].transform('size').astype('int64')
pa['key_group_source_row_ids']=g['source_row_id'].transform(lambda x: '|'.join(map(str,sorted(x))))
pa['key_group_duration_values']=g['sample_duration'].transform(lambda x: '|'.join(sorted(x.astype(str).unique())))
pa['key_group_observation_count_values']=g['observation_count'].transform(lambda x: '|'.join(map(str,sorted(x.unique()))))
# Inventory rollup keyed by monitor site-day; annotate every source row.
site_day=['state_fips','county_fips','site_num','date_local']
sdg=pa.groupby(site_day,dropna=False,sort=False)
pa['site_day_source_row_count']=sdg['source_row_id'].transform('size').astype('int64')
pa['site_day_distinct_poc_count']=sdg['poc'].transform('nunique').astype('int64')
pa['site_day_distinct_key_count']=sdg[key].transform('size').astype('int64') # rows count; correct below unique key count via mapping
# Create proper distinct POC-key count (one per available key)
key_sizes=pa.groupby(key,dropna=False).size().rename('_n').reset_index()
key_sizes=key_sizes[site_day+['poc']].drop_duplicates().groupby(site_day).size().rename('site_day_distinct_key_count').reset_index()
pa=pa.drop(columns='site_day_distinct_key_count').merge(key_sizes,on=site_day,how='left',sort=False,validate='many_to_one')
# preserve original ordering after merge
pa=pa.sort_values('source_row_id',kind='stable')
pa['identity_assessment']=pa['key_group_source_row_count'].map({1:'unique_in_available_key_fields',2:'same_site_poc_day_multiple_reporting_supports_review'}).fillna('multiple_rows_same_key_review')
pa['automatic_removal']=False
# Assertions / aggregate counts
n=len(pa); nsite=pa[site_day].drop_duplicates().shape[0]; nloc=pa[['state_fips','county_fips','site_num']].drop_duplicates().shape[0]
key_sizes_full=pa.groupby(key,dropna=False).size()
full_exact=int(pa['source_row_exact_duplicate'].sum())
collisions=key_sizes_full[key_sizes_full.gt(1)]
assert n==91805 and nloc==50 and nsite==32537
assert int((key_sizes_full==2).sum())==43149 and len(collisions)==43149 and int(collisions.sum())==86298
assert full_exact==0 and pa['source_row_id'].is_unique
assert pa['key_group_source_row_count'].sum()==n # non-applicable? repeated group count sum equals 2*? this won't hold, so remove
