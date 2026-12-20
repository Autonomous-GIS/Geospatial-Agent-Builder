import os,pandas as pd,numpy as np
from pyproj import Geod
from sklearn.neighbors import BallTree
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']; r=pd.read_csv(W+'/results.csv'); h=pd.read_csv(D+'/hospitals.csv'); op=h[h.status.str.strip().str.upper().eq('OPEN')].reset_index(drop=True)
lat=r.tract_internal_point_lat.to_numpy()[:,None]; lon=r.tract_internal_point_lon.to_numpy()[:,None]
# all pair exact geodesics in a vectorized array for an exhaustive nearest-index check
_,_,dist=Geod(ellps='WGS84').inv(np.broadcast_to(lon,(len(r),len(op))),np.broadcast_to(lat,(len(r),len(op))),np.broadcast_to(op.longitude.to_numpy(),(len(r),len(op))),np.broadcast_to(op.latitude.to_numpy(),(len(r),len(op))))
mins=np.argmin(dist,axis=1); expected=op.hospital_id.iloc[mins].to_numpy(); print('ellipsoidal exact index consistency',int((expected==r.nearest_open_hospital_id).sum()),'/',len(r),'max distance delta meters',float(np.max(np.min(dist,axis=1)/1609.344-r.nearest_open_straightline_miles)*1609.344))