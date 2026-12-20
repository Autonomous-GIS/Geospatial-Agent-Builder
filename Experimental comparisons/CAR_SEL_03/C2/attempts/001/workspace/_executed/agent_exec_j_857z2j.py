import pandas as pd, geopandas as gpd,os,numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); t=pd.read_csv(D/'acs_az.csv',dtype={'GEOID':'string'}); x=t[(t['state']=='04')&(t['county']=='019')].copy(); x['below_poverty_est']=pd.to_numeric(x.below_poverty_est,errors='coerce')
v=x.below_poverty_est.dropna()
print(len(x),x.GEOID.nunique(),v.describe(percentiles=[.2,.4,.6,.8,.9,.95,.99]).to_string())
print('unique',v.nunique(),'zeros',int((v==0).sum()),'missing',x.below_poverty_est.isna().sum(),'minmax',v.min(),v.max())
q=np.quantile(v,[0,.2,.4,.6,.8,1]); print('q',q)
# intervals via right-inclusive breaks excluding min
edges=np.unique(q)
print(edges, pd.cut(v,bins=edges,include_lowest=True).value_counts().sort_index().to_dict())
print('all values plausible integer', bool((v%1==0).all()))
