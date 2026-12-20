import os,pathlib,pandas as pd,json,collections
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
h=pd.read_csv(D/'hospitals.csv'); p=pd.read_csv(D/'county_population.csv')
print('state counts',h.state.value_counts(dropna=False).to_dict())
az=h[h.state=='AZ']
print('AZ rows',len(az),'status',az.status.value_counts().to_dict(),'types',az.type.value_counts().to_dict())
print('AZ beds null',az.beds.isna().sum(),'bed totals status/type')
print(az.groupby(['status','type'],dropna=False).agg(rows=('hospital_id','size'),bed_nonnull=('beds','count'),beds_sum=('beds','sum')).to_string())
print('AZ unique fips raw first',sorted(az.county_fips.unique())[:30],len(az.county_fips.unique()))
print('Population Arizona rows')
print(p[p.state_fips==4].to_string(index=False))
print('sample AZ rows')
print(az.head(20).to_string(index=False))
