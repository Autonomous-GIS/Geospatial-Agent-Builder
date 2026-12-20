# brief key summary of four tracts and outside closest hospitals
import os,pandas as pd, geopandas as gpd,numpy as np
from pyproj import Geod
b=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(b+'/hospitals.csv'); t=gpd.read_file(b+'/tracts_pa.gpkg'); h=h[(h.state=='PA')&(h.status=='OPEN')].copy(); ct=t[t.GEOID.str.startswith('42027')].copy();
lat=ct.INTPTLAT.str.replace('+','',regex=False).astype(float).to_numpy();lon=ct.INTPTLON.str.replace('+','',regex=False).astype(float).to_numpy();g=Geod(ellps='WGS84')
def near(s):
 x1,y1,x2,y2=np.broadcast_arrays(lon[:,None],lat[:,None],s.longitude.to_numpy()[None,:],s.latitude.to_numpy()[None,:]); _,_,d=g.inv(x1,y1,x2,y2); d=np.asarray(d).reshape(len(ct),len(s));ix=d.argmin(1);return d[np.arange(len(ct)),ix]/1000,s.iloc[ix].reset_index(drop=True)
dc,hc=near(h[h.county_fips==42027].sort_values('hospital_id').reset_index(drop=True)); ds,hs=near(h.sort_values('hospital_id').reset_index(drop=True)); x=pd.DataFrame({'GEOID':ct.GEOID,'county_km':dc,'pa_km':ds,'county_id':hc.hospital_id,'pa_id':hs.hospital_id,'pa_county':hs.county,'pa_type':hs.type});x['delta']=x.county_km-x.pa_km
print(x[x.delta>1e-6].to_string(index=False));print(x.pa_county.value_counts().to_dict()); print('median',x.county_km.median(),x.pa_km.median(),'means',x.county_km.mean(),x.pa_km.mean());print('county max',x.loc[x.county_km.idxmax()].to_dict());print('state max',x.loc[x.pa_km.idxmax()].to_dict())