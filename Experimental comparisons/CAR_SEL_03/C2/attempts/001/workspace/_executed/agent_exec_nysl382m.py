import geopandas as gpd,pandas as pd,os,numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(D/'tracts_az.gpkg'); t=pd.read_csv(D/'acs_az.csv',dtype={'GEOID':'string'})
t['below_poverty_est']=pd.to_numeric(t.below_poverty_est,errors='coerce')
t['poverty_universe_est']=pd.to_numeric(t.poverty_universe_est,errors='coerce')
x=t[t.county.eq('019') & t.state.eq('04')]
print('Pima rows',len(x),'distinct GEOIDs',x.GEOID.nunique(),'missing count',x.below_poverty_est.isna().sum(),'zeros',(x.below_poverty_est==0).sum())
print(x.below_poverty_est.describe(percentiles=[.1,.2,.25,.4,.5,.6,.75,.8,.9,.95,.99]).to_string())
print('universe',x.poverty_universe_est.describe().to_string(),'neg', (x.below_poverty_est<0).sum(), 'decimal', (x.below_poverty_est.dropna()%1!=0).sum())
print('table/geos Pima IDs',g[g.COUNTYFP.eq('019')].shape, 'geo county keys',g.COUNTYFP.value_counts().head())
print('ids difference table-geos:',len(set(x.GEOID)-set(g.GEOID)), len(set(g[g.COUNTYFP.eq('019')].GEOID)-set(x.GEOID)))
print('quantiles',x.below_poverty_est.quantile([0,.2,.4,.6,.8,1]).to_dict())
print('county names',x.NAME.head(3).tolist(), x.NAME.tail(3).tolist())
