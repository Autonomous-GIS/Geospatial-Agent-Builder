import geopandas as gpd,pandas as pd, numpy as np, os
from pathlib import Path
b=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(b/'tracts_wa.gpkg'); a=pd.read_csv(b/'acs_wa.csv',dtype={'GEOID':'string'})
g['GEOID']=g.GEOID.astype(str)
x=g[g.COUNTYFP=='033'].copy().merge(a,on='GEOID',how='left',validate='one_to_one')
print('county n',len(x),'acs joined',x.poverty_universe_est.notna().sum(),'duplicated?',x.GEOID.duplicated().sum())
print('GEOID examples',x.GEOID.head().tolist())
print('acs NA',x[['poverty_universe_est','below_poverty_est']].isna().sum().to_dict())
print('denom<=0',((x.poverty_universe_est<=0)&x.poverty_universe_est.notna()).sum())
x['rate']=x.below_poverty_est/x.poverty_universe_est
print(x[['poverty_universe_est','below_poverty_est','rate']].describe(percentiles=[.1,.25,.5,.75,.9]).to_string())
print('neg / > denominator',((x.below_poverty_est<0)|(x.below_poverty_est>x.poverty_universe_est)).sum())
print('ties',x.rate.value_counts().head(10).to_dict())
print('libs')
try:
 import mapclassify; print(mapclassify.__version__)
except Exception as e: print('mapclassify err',e)
