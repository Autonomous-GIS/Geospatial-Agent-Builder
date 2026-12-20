import pandas as pd, geopandas as gpd,os,numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); t=pd.read_csv(D/'acs_az.csv',dtype={'GEOID':'string'}); x=t[(t['state']==4)&(t['county']==19)].copy(); v=x.below_poverty_est.dropna()
print('n',len(x),x.GEOID.nunique(),'stats',v.describe(percentiles=[.2,.4,.6,.8,.9,.95,.99]).to_dict())
print('unique',v.nunique(),'zeros',int((v==0).sum()),'missing',x.below_poverty_est.isna().sum(),'minmax',v.min(),v.max(), 'noninteger',int((v%1!=0).sum()))
q=np.quantile(v,[0,.2,.4,.6,.8,1]); print('q',q)
# quantile cuts determine group distribution via ranks, robust ties; list actual ranges
for i,lo in enumerate(q[:-1]):
 hi=q[i+1]
 if i <4: m=(v>=lo)&(v<=hi) if i==0 else (v>lo)&(v<=hi)
 else: m=(v>lo)&(v<=hi)
 print(i+1,int(m.sum()),float(v[m].min()) if m.any() else None,float(v[m].max()) if m.any() else None)
