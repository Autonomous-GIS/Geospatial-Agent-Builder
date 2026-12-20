import pandas as pd, os
root=os.environ['AGENT_DATA_DIR']
h=pd.read_csv(root+'/hospitals.csv'); print('county vals',h[h.county_fips.astype(str).str.zfill(5).str.endswith('453')][['county','county_fips']].drop_duplicates().to_string(index=False))
# county fips numeric actual maybe 48453 inspect
for c in ['county_fips','county']:
 print(c, h[h[c].astype(str).str.contains('48453|Travis',case=False,na=False)].shape)
print(h[h.county.str.contains('Travis',case=False,na=False)].to_string(index=False))
print('\nstatus types'); print(h.status.value_counts(dropna=False)); print(h.type.value_counts(dropna=False).head(20))
cp=pd.read_csv(root+'/county_population.csv',dtype={'GEOID':str}); print(cp[cp.county_name.str.contains('Travis')].to_string(index=False))
acs=pd.read_csv(root+'/acs_tx.csv',dtype={'GEOID':str}); print(acs[acs.county.str.zfill(3)=='453'].shape); print(acs[acs.county.str.zfill(3)=='453'].head().to_string(index=False))