import os, geopandas as gpd,pandas as pd,numpy as np
from pathlib import Path
from shapely.geometry import Point
r=Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(r/'tracts_pa.gpkg'); a=pd.read_csv(r/'acs_pa.csv',dtype={'GEOID':str})
h=pd.read_csv(r/'hospitals.csv')
sel=g[g.COUNTYFP.astype(str).str.zfill(3)=='027']
x=sel.merge(a,on='GEOID',how='left',validate='one_to_one')
x['rate']=x.below_poverty_est/x.poverty_universe_est*100
print(x[['GEOID','poverty_universe_est','below_poverty_est','rate']].describe().to_string())
print('missing',x[['poverty_universe_est','below_poverty_est']].isna().sum().to_dict(),'zero den',sum(x.poverty_universe_est==0),'bad',sum(x.rate.isna()))
print('quantiles',x.rate.quantile([0,.2,.4,.6,.8,1]).to_dict())
print('join unmatched',x.poverty_universe_est.isna().sum(),'IDs dup',a.GEOID.duplicated().sum())
print('tract valid',sel.geometry.is_valid.sum(),len(sel), 'area etc')
print('hospital duplicate IDs',h.hospital_id.duplicated().sum(),'invalid coords',(~h.latitude.between(-90,90)|~h.longitude.between(-180,180)).sum())
