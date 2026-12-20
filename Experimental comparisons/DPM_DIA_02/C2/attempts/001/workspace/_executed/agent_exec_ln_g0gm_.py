import pandas as pd,os
f=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(f); d.insert(0,'source_row_id',range(len(d))); pa=d[d.state_fips.eq(42)].copy(); key=['state_fips','county_fips','site_num','poc','date_local'];
g=pa.groupby(key,dropna=False).size(); dupkeys=g[g>1].index
s=pa.set_index(key).loc[dupkeys].reset_index()
print('dupe key group sizes',g[g>1].value_counts().to_dict())
print('rows subset:')
print(s.head(16).to_string(index=False))
print('\nvalues variation in duplicate-key groups')
for c in ['latitude','longitude','pm25_daily_mean','units','observation_count','sample_duration']:
 vals=s.groupby(key,dropna=False)[c].nunique(dropna=False)
 print(c,'groups varying',int((vals>1).sum()),'values',vals.value_counts().head().to_dict())
print('\nexact repeats on all source fields',pa.drop(columns='source_row_id').duplicated(keep=False).sum())
# Date and daily loc stats
print('PA local days',pa.date_local.nunique(),'site-days',pa[['state_fips','county_fips','site_num','date_local']].drop_duplicates().shape[0])
print('key distinct',pa[key].drop_duplicates().shape[0])
