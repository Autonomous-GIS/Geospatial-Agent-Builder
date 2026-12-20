import os, json, hashlib, platform
from pathlib import Path
import pandas as pd
root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE']); out.mkdir(parents=True,exist_ok=True)
src=root/'pm25_daily.csv'; df=pd.read_csv(src); df.insert(0,'source_row_id',range(len(df)))
pa=df.loc[df.state_fips.eq(42)].copy(); raw_cols=list(df.columns[1:])
key=['state_fips','county_fips','site_num','poc','date_local']; site_day=['state_fips','county_fips','site_num','date_local']
pa['source_row_exact_duplicate']=pa.duplicated(subset=raw_cols,keep=False)
g=pa.groupby(key,dropna=False,sort=False)
pa['key_group_source_row_count']=g['source_row_id'].transform('size').astype('int64')
pa['key_group_source_row_ids']=g['source_row_id'].transform(lambda x:'|'.join(map(str,sorted(x))))
pa['key_group_duration_values']=g['sample_duration'].transform(lambda x:'|'.join(sorted(x.astype(str).unique())))
pa['key_group_observation_count_values']=g['observation_count'].transform(lambda x:'|'.join(map(str,sorted(x.unique()))))
sdg=pa.groupby(site_day,dropna=False,sort=False)
pa['site_day_source_row_count']=sdg['source_row_id'].transform('size').astype('int64')
pa['site_day_distinct_poc_count']=sdg['poc'].transform('nunique').astype('int64')
key_day=pa[key].drop_duplicates().groupby(site_day).size().rename('site_day_distinct_key_count').reset_index()
pa=pa.merge(key_day,on=site_day,how='left',sort=False,validate='many_to_one').sort_values('source_row_id',kind='stable')
pa['identity_assessment']=pa['key_group_source_row_count'].map({1:'unique_in_available_key_fields',2:'same_site_poc_day_multiple_reporting_supports_review'}).fillna('multiple_rows_same_key_review')
pa['automatic_removal']=False
n=len(pa); nsite=pa[site_day].drop_duplicates().shape[0]; nloc=pa[['state_fips','county_fips','site_num']].drop_duplicates().shape[0]
key_sizes=pa.groupby(key,dropna=False).size(); collisions=key_sizes[key_sizes.gt(1)]
assert n==91805 and nloc==50 and nsite==32537
assert int((key_sizes==2).sum())==43149 and len(collisions)==43149 and int(collisions.sum())==86298
assert int(pa.source_row_exact_duplicate.sum())==0 and pa.source_row_id.is_unique
assert (pa.key_group_source_row_count.isin([1,2])).all()
assert len(pa)==len(df[df.state_fips.eq(42)]) and pa.source_row_id.tolist()==df.loc[df.state_fips.eq(42),'source_row_id'].tolist()
# Compare fields within duplicated key groups
vary={c:0 for c in raw_cols if c not in key}
for _,grp in pa.groupby(key,dropna=False):
 if len(grp)>1:
  for c in vary:
   if grp[c].nunique(dropna=False)>1: vary[c]+=1
print('PA source records',n,'locs',nloc,'site-days',nsite,'distinct keys',len(key_sizes))
print('group sizes',key_sizes.value_counts().sort_index().to_dict(),'exact source-row copies',int(pa.source_row_exact_duplicate.sum()))
print('key group fields varying within duplicated groups',vary)
print('duration pairs',pa.loc[pa.key_group_source_row_count.eq(2),'key_group_duration_values'].value_counts().to_dict())
print('result equal/diff in key collision groups:')
results=pa[pa.key_group_source_row_count.eq(2)].groupby(key).pm25_daily_mean.nunique()
print('same',int((results==1).sum()),'different',int((results>1).sum()))
print('site day count distribution',pa[site_day].drop_duplicates().site_num.size if False else pa.groupby(site_day).size().value_counts().sort_index().to_dict())
print('POC per location-day distribution',pa[site_day+['poc']].drop_duplicates().groupby(site_day).size().value_counts().sort_index().to_dict())
