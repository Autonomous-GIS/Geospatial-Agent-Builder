import pandas as pd, geopandas as gpd, os, numpy as np
from pyproj import Geod
p=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(p+'/tracts_az.gpkg'); h=pd.read_csv(p+'/hospitals.csv')
t=g[(g.STATEFP.astype(str).str.zfill(2)=='04')&(g.COUNTYFP.astype(str).str.zfill(3)=='021')].copy().sort_values('GEOID')
o=h[h.status.astype(str).str.strip().str.upper().eq('OPEN')]
geod=Geod(ellps='WGS84')
lat=pd.to_numeric(t.INTPTLAT.str.replace('+','',regex=False),errors='raise').to_numpy()
lon=pd.to_numeric(t.INTPTLON,errors='raise').to_numpy()
d=np.empty((len(t),len(o)))
for i,(x,y) in enumerate(zip(lon,lat)):
 _,_,dist=geod.inv(np.full(len(o),x),np.full(len(o),y),o.longitude.to_numpy(),o.latitude.to_numpy())
 d[i]=dist
c5=(d<=5000).sum(axis=1); c10=(d<=10000).sum(axis=1)
print(len(t), len(o), '5',int((c5>0).sum()), '10',int((c10>0).sum()),'zero to positive',int(((c5==0)&(c10>0)).sum()),'counts of transitions')
print(pd.Series(c5).value_counts().sort_index().to_dict(),pd.Series(c10).value_counts().sort_index().to_dict())
print('added tracts',t.loc[(c5==0)&(c10>0),['GEOID','NAME']].assign(n5=c5[(c5==0)&(c10>0)],n10=c10[(c5==0)&(c10>0)]).to_string(index=False))