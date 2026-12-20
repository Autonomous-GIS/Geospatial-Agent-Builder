import os,pandas as pd,geopandas as gpd,numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
d=pd.read_csv(w/'results.csv',dtype={'GEOID':str}); g=gpd.read_file(D/'tracts_wa.gpkg'); g=g[(g.STATEFP.astype(str)=='53')&(g.COUNTYFP.astype(str)=='033')].to_crs('EPSG:5070')
g['compact']=4*np.pi*g.geometry.area/g.geometry.length**2
x=d.merge(g[['GEOID','compact']],on='GEOID'); x['delta']=x.share_difference_pp
for label,criterion in [('Census ALAND',x.ALAND_m2<=x.ALAND_m2.quantile(.25)),('projected polygon area',g.geometry.area.to_numpy() if False else x.ALAND_m2<=x.ALAND_m2.quantile(.25))]:
 z=x[criterion]; print(label,len(z),'median area km2',z.ALAND_m2.median()/1e6,'absdelta med p95 max',z.delta.abs().median(),z.delta.abs().quantile(.95),z.delta.abs().max(),'over1',int((z.delta.abs()>1).sum()))
z=x[x.compact<=x.compact.quantile(.25)];print('least compact',len(z),'ALAND med km2',z.ALAND_m2.median()/1e6,'compact median',z.compact.median(),'absdelta med p95 max',z.delta.abs().median(),z.delta.abs().quantile(.95),z.delta.abs().max())
