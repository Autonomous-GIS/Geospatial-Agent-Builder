import os, geopandas as gpd,pandas as pd,numpy as np
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(r/'tracts_az.gpkg'); d=pd.read_csv(r/'acs_az.csv',dtype={'GEOID':str})
j=g.merge(d,on='GEOID',how='left',validate='one_to_one',suffixes=('_geom','_acs'))
p=j[j.COUNTYFP=='021'].copy()
print('columns',p.columns.tolist())
print('zero den',p.loc[p.poverty_universe_est.eq(0),['GEOID','NAME_acs','below_poverty_est','poverty_universe_est']].to_string(index=False))
p['rate']=100*p.below_poverty_est/p.poverty_universe_est.replace({0:np.nan})
p['diff']=p.rate-20
for label,q in [('low',p.nsmallest(5,'rate')),('high',p.nlargest(5,'rate'))]:
 print(label,q[['GEOID','NAME_acs','poverty_universe_est','below_poverty_est','rate','diff']].to_string(index=False))
# category plan counts
bins=[-np.inf,-10,-5,0,5,10,np.inf]
labels=['>10 pp below','5–10 pp below','0–5 pp below','0–5 pp above','5–10 pp above','>10 pp above']
print('class counts',pd.cut(p['diff'],bins=bins,labels=labels).value_counts(sort=False).to_dict())
print('versions')
import geopandas, matplotlib
print(geopandas.__version__,pd.__version__,matplotlib.__version__)