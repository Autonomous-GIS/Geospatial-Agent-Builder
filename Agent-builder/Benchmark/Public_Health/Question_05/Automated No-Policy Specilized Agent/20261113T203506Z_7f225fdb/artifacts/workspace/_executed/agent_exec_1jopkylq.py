import pandas as pd, os, numpy as np, json
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
p=pd.read_csv(os.path.join(D,'places_nyc_tracts.csv'),dtype={'tractfips':str})
s=pd.read_csv(os.path.join(D,'svi_nyc_tracts.csv'),dtype={'FIPS':str})
print('PLACES geography county counts',p.countyname.value_counts().to_dict())
print('keys unique',p.tractfips.nunique(),s.FIPS.nunique(),'duplicates',p.tractfips.duplicated().sum(),s.FIPS.duplicated().sum())
print('key length',p.tractfips.str.len().value_counts().to_dict(),s.FIPS.str.len().value_counts().to_dict())
print('intersection',len(set(p.tractfips)&set(s.FIPS)),'places only',len(set(p.tractfips)-set(s.FIPS)),'svi only',len(set(s.FIPS)-set(p.tractfips)))
print('SVI missing / sentinel')
for c in s.columns[3:]: print(c,'na',s[c].isna().sum(),'sentinel',int((s[c]==-999).sum()),'valid',int((s[c].notna()&(s[c]!=-999)).sum()))
print('Asthma missing',p.casthma_crudeprev.isna().sum(),'CI missing',p.casthma_crude95ci.isna().sum(),'rows',len(p))
