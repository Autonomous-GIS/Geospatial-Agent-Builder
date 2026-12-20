import os, geopandas as gpd, pandas as pd, numpy as np
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(r/'tracts_az.gpkg'); d=pd.read_csv(r/'acs_az.csv',dtype={'GEOID':str,'county':str,'state':str})
j=g.merge(d,on='GEOID',how='left',validate='one_to_one',indicator=True)
p=j[j.COUNTYFP=='021'].copy()
p['rate']=100*p.below_poverty_est/p.poverty_universe_est; p['diff']=p.rate-20
print('join status',j._merge.value_counts().to_dict(),'pinal',len(p),'denom zero', (p.poverty_universe_est==0).sum(),'bad numerator',((p.below_poverty_est<0)|(p.below_poverty_est>p.poverty_universe_est)).sum())
print('bounds',p.rate.min(),p.rate.max(),'mean',p.rate.mean(),'weighted',100*p.below_poverty_est.sum()/p.poverty_universe_est.sum(),'exact20',np.isclose(p.rate,20,atol=1e-12).sum())
print('quantiles',p.rate.quantile([0,.1,.25,.5,.75,.9,1]).to_dict())
print('top low',p.nsmallest(5,'rate')[['NAME','poverty_universe_est','below_poverty_est','rate','diff']].to_string(index=False))
print('top high',p.nlargest(5,'rate')[['NAME','poverty_universe_est','below_poverty_est','rate','diff']].to_string(index=False))
print('tract code unique',p.GEOID.nunique(),'county names',p.NAME.str.extract(r'; (.*?);')[0].value_counts().to_dict())