import os,pandas as pd
f=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(f)
df.insert(0,'source_row_id',range(len(df)))
print('shape',df.shape)
print('state counts\n',df.state_fips.value_counts().head(20).to_string())
print('nulls\n',df.isna().sum().to_string())
print('date range',df.date_local.min(),df.date_local.max())
pa=df[df.state_fips.eq(42)].copy()
print('PA rows',len(pa),'date',pa.date_local.min(),pa.date_local.max())
print('PA unique loc IDs',pa[['state_fips','county_fips','site_num']].drop_duplicates().shape[0], 'poc streams',pa[['state_fips','county_fips','site_num','poc']].drop_duplicates().shape[0])
print('PA descriptive categorical')
for c in ['units','sample_duration','poc']:
 print(c,pa[c].value_counts(dropna=False).head(20).to_dict())
print('coordinate cardinality / loc coord conflicts')
grp=pa.groupby(['state_fips','county_fips','site_num'])[['latitude','longitude']].nunique(dropna=False)
print('locs coord conflict',((grp>1).any(axis=1)).sum(), 'max',grp.max().to_dict())
# duplicate records under identity key
key=['state_fips','county_fips','site_num','poc','date_local']
print('PA key duplicated rows',pa.duplicated(key,keep=False).sum(),'groups',pa.groupby(key,dropna=False).size().gt(1).sum())
print('all fields exact duplicates',pa.drop(columns=['source_row_id']).duplicated(keep=False).sum())
print('site/day collisions across poc',pa.groupby(['state_fips','county_fips','site_num','date_local']).size().describe().to_string())