import pandas as pd, os
p=os.environ['AGENT_DATA_DIR']
h=pd.read_csv(p+'/hospitals.csv',dtype={'county_fips':str})
tx=h[h.state.eq('TX')]
print(tx.shape); print(tx.head(10).to_string(index=False));
for c in ['status','type','trauma','helipad']:
 print('\n',c,tx[c].value_counts(dropna=False).to_dict())
print('fips null',tx.county_fips.isna().sum(),tx.county_fips.head())
print('counts by county',tx.groupby(['county','county_fips']).size().sort_values(ascending=False).head(12))
