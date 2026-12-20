import os, geopandas as gpd, pandas as pd, numpy as np
from pathlib import Path
from libpysal.weights import Queen, KNN
from esda import Moran, Moran_Local
from statsmodels.stats.multitest import multipletests
root=Path(os.environ['AGENT_DATA_DIR'])
acs=pd.read_csv(root/'acs_tx.csv',dtype={'GEOID':str,'state':str,'county':str})
g=gpd.read_file(root/'tracts_tx.gpkg',layer='tracts')
g['GEOID']=g.GEOID.astype(str)
acs['GEOID']=acs.GEOID.astype(str)
# Travis County, Texas
x=g[(g.STATEFP.astype(str).str.zfill(2)=='48')&(g.COUNTYFP.astype(str).str.zfill(3)=='453')].merge(acs[['GEOID','poverty_universe_est','below_poverty_est']],on='GEOID',how='left',validate='one_to_one')
x=x.sort_values('GEOID').reset_index(drop=True)
x['poverty_rate']=x.below_poverty_est/x.poverty_universe_est
print('rows',len(x),'missing',x[['poverty_universe_est','below_poverty_est']].isna().sum().to_dict(),'denom nonpositive',int((x.poverty_universe_est<=0).sum()),'invalid rate',int((~np.isfinite(x.poverty_rate)).sum()))
print('rate describe',x.poverty_rate.describe().to_dict())
print('CRS',x.crs)
# Confirm joins and observations with valid denominators
x=x[np.isfinite(x.poverty_rate)&(x.poverty_universe_est>0)].copy().reset_index(drop=True)
y=x.poverty_rate.to_numpy(float)
# weights, source ordering matches sorted x
wq=Queen.from_dataframe(x, use_index=False)
wq.transform='r'
proj=x.to_crs(x.estimate_utm_crs())
coords=np.column_stack([proj.geometry.centroid.x,proj.geometry.centroid.y])
wk=KNN.from_array(coords,k=6)
wk.transform='r'
print('weights Queen',wq.n,'islands',len(wq.islands),'components',wq.n_components,'neighbor range',min(map(len,wq.neighbors.values())),max(map(len,wq.neighbors.values())))
print('weights KNN',wk.n,'islands',len(wk.islands),'components',wk.n_components,'neighbor range',min(map(len,wk.neighbors.values())),max(map(len,wk.neighbors.values())))
print('projected',proj.crs)
# Esda local quadrant coding
import inspect
print('Moran_Local docs',Moran_Local.__doc__[:1500])
