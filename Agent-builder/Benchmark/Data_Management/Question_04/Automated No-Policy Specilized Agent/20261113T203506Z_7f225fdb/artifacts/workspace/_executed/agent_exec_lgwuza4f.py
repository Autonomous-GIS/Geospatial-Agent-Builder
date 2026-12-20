import pandas as pd, os
b=os.environ['AGENT_DATA_DIR']
for f in ['facility_inventory_a.csv','facility_inventory_b.csv']:
 df=pd.read_csv(os.path.join(b,f));print(f,df.to_string(index=False))
df=pd.read_csv(os.path.join(b,'facilities_brooklyn.csv'))
print('\nshape',df.shape,'uid unique',df.uid.nunique(),'dups',df.uid.duplicated().sum())
for c in ['address','bin','bbl','facname','facgroup','datasource']:
 print(c, 'nonnull',df[c].notna().sum(),'unique',df[c].nunique(),'dup rows among nonnull',df[c].duplicated(keep=False).sum())
print('\nboro values',df.boro.value_counts(dropna=False).to_dict(),'borocode',df.borocode.value_counts(dropna=False).to_dict(),'city',df.city.value_counts(dropna=False).head(10).to_dict())
print('\nnull key rows')
print(df[['uid','facname','address','bin','bbl','latitude','longitude','datasource']].isna().sum().to_string())