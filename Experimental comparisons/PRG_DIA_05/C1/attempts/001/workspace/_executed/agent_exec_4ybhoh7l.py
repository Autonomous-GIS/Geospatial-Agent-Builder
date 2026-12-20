import os,pathlib, pandas as pd,numpy as np, geopandas as gpd
from pyproj import Geod,Transformer
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
t=gpd.read_file(r/'tracts_az.gpkg'); h=pd.read_csv(r/'hospitals.csv'); o=h[h.status.str.strip().str.upper().eq('OPEN')].reset_index(drop=True); out=pd.read_csv(w/'results.csv')
assert len(out)==len(t)==1765 and out.GEOID.is_unique and out.nearest_hospital_id.notna().all()
# Independent spherical distances and raw degree-space diagnostic
lat=t.INTPTLAT.astype(float).to_numpy();lon=t.INTPTLON.astype(float).to_numpy();hlat=o.latitude.to_numpy();hlon=o.longitude.to_numpy()
rad=np.pi/180;p1=lat[:,None]*rad;p2=hlat[None,:]*rad;dp=p2-p1;dl=(hlon[None,:]-lon[:,None])*rad
z=np.sin(dp/2)**2+np.cos(p1)*np.cos(p2)*np.sin(dl/2)**2
hav=6371.0088*2*np.arcsin(np.sqrt(np.clip(z,0,1))); ih=hav.argmin(1)
geo=np.hypot(lat[:,None]-hlat[None,:],lon[:,None]-hlon[None,:]); ig=geo.argmin(1)
# actual geod winner id indices mapping to original open rows
mapid={x:i for i,x in enumerate(o.hospital_id)}
iresult=np.array([mapid[x] for x in out.nearest_hospital_id])
print('output distances bounds/median',out.nearest_distance_km.min(),out.nearest_distance_km.median(),out.nearest_distance_km.max())
print('sphere disagreements',sum(ih!=iresult),'degree disagreements',sum(ig!=iresult),'selected nonAZ',sum(out.nearest_hospital_state!='AZ'))
print('margin <=.001, <=.01 km',sum(out.runner_up_margin_km<=.001),sum(out.runner_up_margin_km<=.01),'min margin',out.runner_up_margin_km.min())
for i in np.flatnonzero(ih!=iresult):
 print('sphere case',out.iloc[i].GEOID,'geod winner',out.iloc[i].nearest_hospital_id, 'distance',out.iloc[i].nearest_distance_km,'runner',out.iloc[i].runner_up_hospital_id,out.iloc[i].runner_up_distance_km,'sphere winner',o.hospital_id.iloc[ih[i]], 'sphere dists',hav[i,iresult[i]],hav[i,ih[i]])
# exact independent geod recalculation compare in sample and all selected
geod=Geod(ellps='WGS84'); ds=[]
for i in range(len(t)):
 j=iresult[i]; ds.append(geod.inv(lon[i],lat[i],hlon[j],hlat[j])[2]/1000)
print('independent geod max diff vs CSV',np.max(abs(np.asarray(ds)-out.nearest_distance_km)))
print('open status/state count',len(o),o.state.value_counts().to_dict(),'AZ open',sum(o.state=='AZ'))