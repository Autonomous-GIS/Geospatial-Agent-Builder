import geopandas as gpd, pandas as pd, numpy as np, os, importlib.util
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(root/'tracts_wa.gpkg'); d=pd.read_csv(root/'acs_wa.csv',dtype={'GEOID':str})
g['GEOID']=g.GEOID.astype(str).str.zfill(11)
k=g[g.STATEFP.astype(str).str.zfill(2).eq('53') & g.COUNTYFP.astype(str).str.zfill(3).eq('033')].copy()
m=k.merge(d,on='GEOID',how='outer',indicator=True,suffixes=('_geo','_data'))
print('King geographies',len(k),'merged statuses',m._merge.value_counts().to_dict())
print('ID unique',k.GEOID.is_unique,'geo null/empty/invalid',k.geometry.isna().sum(),k.geometry.is_empty.sum(),(~k.geometry.is_valid).sum())
print('features',k.crs,k.geometry.geom_type.value_counts().to_dict())
print('rate candidate valid denominator',((m.poverty_universe_est>0)&m.below_poverty_est.notna()).sum(),'zeros denom',(m.poverty_universe_est==0).sum())
print('packages', {p:bool(importlib.util.find_spec(p)) for p in ['libpysal','esda','scipy','statsmodels']})
print(m.loc[m._merge!='both',['GEOID','NAME_geo','NAME_data','_merge']].head(10).to_string(index=False))
print('county data count',d.GEOID.str[2:5].value_counts().head())