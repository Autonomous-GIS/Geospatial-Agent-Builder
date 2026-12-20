import geopandas as gpd,pandas as pd,numpy as np,os
from pathlib import Path
from mapclassify import NaturalBreaks, Quantiles
b=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(b/'tracts_wa.gpkg'); a=pd.read_csv(b/'acs_wa.csv',dtype={'GEOID':'string'}); g['GEOID']=g.GEOID.astype(str)
x=g[g.COUNTYFP=='033'].merge(a,on='GEOID',how='left'); x['rate']=x.below_poverty_est/x.poverty_universe_est
z=x.loc[np.isfinite(x.rate),'rate'].to_numpy()
for label,C in [('Q',Quantiles),('N',NaturalBreaks)]:
 c=C(z,k=5); print(label,'bins',c.bins,'counts',c.counts)
 print('range',z.min(),z.max())
q=Quantiles(z,k=5).yb; n=NaturalBreaks(z,k=5).yb
print('exact match',sum(q==n),'different',sum(q!=n))
for k in [3,4]:
 qi=set(x.loc[np.isfinite(x.rate)].iloc[np.where(q==4)[0]].GEOID) if k==4 else set()
print('top5 quantile count',sum(q==4),'natural',sum(n==4))
Q=set(x.loc[np.isfinite(x.rate)].iloc[np.where(q==4)[0]].GEOID);N=set(x.loc[np.isfinite(x.rate)].iloc[np.where(n==4)[0]].GEOID)
print('top class intersect',len(Q&N),'q only',len(Q-N),'n only',len(N-Q))
print('county names',x.NAMELSAD.head().tolist())
print(x.loc[x.poverty_universe_est==0,['GEOID','NAME','poverty_universe_est','below_poverty_est']].to_string(index=False))