import os,pandas as pd,geopandas as gpd,numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
d=pd.read_csv(w/'results.csv',dtype={'GEOID':str}); g=gpd.read_file(D/'tracts_wa.gpkg'); g=g[(g.STATEFP.astype(str)=='53')&(g.COUNTYFP.astype(str)=='033')].to_crs('EPSG:5070')
g['compact']=4*np.pi*g.geometry.area/g.geometry.length**2
x=d.merge(g[['GEOID','compact']],on='GEOID'); x['delta']=x.share_difference_pp
for label, criterion in [('Census ALAND bottom quartile',x.ALAND_m2<=x.ALAND_m2.quantile(.25)),('planar geometry area bottom quartile',x.AL... if False else x.ALAND_m2<=x.ALAND_m2.quantile(.25))]:
 z=x[criterion]; print(label,len(z),z.ALAND_m2.median()/1e6,z.delta.abs().median(),z.delta.abs().quantile(.95),z.delta.abs().max(),(z.delta.abs()>1).sum())
z=x[x.compact<=x.compact.quantile(.25)];print('least compact',len(z),z.ALAND_m2.median()/1e6,z.compact.median(),z.delta.abs().median(),z.delta.abs().quantile(.95),z.delta.abs().max())
print('ALAND smallest',x.loc[x.ALAND_m2.idxmin(),['GEOID','ALAND_m2','center_valid_cells','all_touched_valid_cells','share_difference_pp']].to_dict())
