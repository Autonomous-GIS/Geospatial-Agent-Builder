import pandas as pd, json, numpy as np
p='/tmp/gis_run_vg21aj75/input/hospitals.csv'
df=pd.read_csv(p)
sub=df[(df.state.astype(str).str.upper()=='WA') & (df.county.astype(str).str.casefold()=='king')]
print('subset',sub.shape)
print(sub.status.value_counts(dropna=False).to_dict())
print('columns/nulls\n',sub.isna().sum().to_dict())
print('bed value stats',sub.beds.describe().to_dict(), 'bed unique low',sorted(sub.beds.dropna().unique())[:20])
print('county fips',sub.county_fips.value_counts(dropna=False).to_dict())
print(sub[['hospital_id','name','county','county_fips','latitude','longitude','beds','type','status']].to_string(index=False))
