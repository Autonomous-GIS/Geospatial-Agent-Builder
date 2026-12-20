import pandas as pd, os, numpy as np
p=os.environ['AGENT_DATA_DIR']
a=pd.read_csv(p+'/health_indicator_options.csv',dtype={'tractfips':str})
b=pd.read_csv(p+'/places_nyc_tracts.csv',dtype={'tractfips':str})
print('dups',a.tractfips.duplicated().sum(),b.tractfips.duplicated().sum(),'set diff',len(set(a.tractfips)^set(b.tractfips)))
print('boroughs',b.countyname.value_counts().to_dict())
print('geoloc',b.geolocation.head(6).tolist())
for c in ['casthma_crudeprev','diabetes_crudeprev']:
 print(c, 'n missing',a[c].isna().sum(),'range',a[c].min(),a[c].max(),'quantiles',a[c].quantile([.5,.8,.9,.95,.99]).to_dict())
 print('matches second', (a[c].values==b[c].values).all())
print('population missing',b.totalpopulation.isna().sum(),b.totalpopulation.sum())