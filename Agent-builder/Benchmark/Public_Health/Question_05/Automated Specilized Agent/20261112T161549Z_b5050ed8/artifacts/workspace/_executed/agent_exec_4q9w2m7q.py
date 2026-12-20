import pandas as pd, os, numpy as np
b=os.environ['AGENT_DATA_DIR']
p=pd.read_csv(os.path.join(b,'places_nyc_tracts.csv'),dtype={'tractfips':str})
s=pd.read_csv(os.path.join(b,'svi_nyc_tracts.csv'),dtype={'FIPS':str})
print(s.head(5).to_string(index=False)); print('SVI dtypes',s.dtypes.to_dict());
for c in s.columns[3:]: print(c, 'NA',s[c].isna().sum(),'sentinels',s[c].value_counts(dropna=False).head(8).to_dict(),'range',s[c].min(),s[c].max())
print('places geographies by county',p.groupby(['countyname','countyfips']).size().to_dict())
print('SVI county ids',s.STCNTY.value_counts().sort_index().to_dict())
print('fips unique lengths',s.FIPS.astype(str).str.len().value_counts().to_dict())
print('SVI -999 all columns rows',s[(s.iloc[:,3:]==-999).any(axis=1)].shape)
print('SVI NA row stats',s.isna().sum().to_dict())
