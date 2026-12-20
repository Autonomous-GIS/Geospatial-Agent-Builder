import os, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
from pyproj import Geod
base=Path(os.environ['AGENT_DATA_DIR']); tr=gpd.read_file(base/'tracts_az.gpkg',layer='tracts'); h=pd.read_csv(base/'hospitals.csv')
p=tr[(tr.STATEFP=='04')&(tr.COUNTYFP=='021')].copy(); lat=pd.to_numeric(p.INTPTLAT).to_numpy(); lon=pd.to_numeric(p.INTPTLON).to_numpy()
h=h[h.status.eq('OPEN')].copy(); geod=Geod(ellps='WGS84')
# broadcast all pair inverse geodesic
lo1=np.broadcast_to(lon[:,None],(len(lon),len(h))); la1=np.broadcast_to(lat[:,None],(len(lat),len(h)))
lo2=np.broadcast_to(h.longitude.to_numpy()[None,:],lo1.shape); la2=np.broadcast_to(h.latitude.to_numpy()[None,:],la1.shape)
_,_,D=geod.inv(lo1,la1,lo2,la2)
c5=(D<=5000).sum(1); c10=(D<=10000).sum(1)
print('geod all',len(h),c5.sum(),c10.sum(),(c5>0).sum(),(c10>0).sum(),((c5==0)&(c10>0)).sum(),((c10==0)).sum(),(c10>c5).sum())
# Compare statewide AZ subset
ha=h[h.state.eq('AZ')].copy(); lo2a=np.broadcast_to(ha.longitude.to_numpy()[None,:],(len(lat),len(ha))); la2a=np.broadcast_to(ha.latitude.to_numpy()[None,:],lo2a.shape)
_,_,Da=geod.inv(lo1[:,:len(ha)] if False else np.broadcast_to(lon[:,None],lo2a.shape),np.broadcast_to(lat[:,None],lo2a.shape),lo2a,la2a)
ca5=(Da<=5000).sum(1);ca10=(Da<=10000).sum(1)
print('AZ geod',len(ha),ca5.sum(),ca10.sum(),(ca5>0).sum(),(ca10>0).sum(),((ca5==0)&(ca10>0)).sum(),(ca10==0).sum())
# where nonAZ within geodesic 10km? show closest
nonaz=np.where(h.state.ne('AZ'))[0]
if len(nonaz): print('nearest nonAZ overall geod km',float(D[:,nonaz].min()/1000),'count <=10',int((D[:,nonaz]<=10000).sum()))
