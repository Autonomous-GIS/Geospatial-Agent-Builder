import os,pandas as pd, geopandas as gpd, numpy as np
from pyproj import Geod
b=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(b+'/hospitals.csv'); t=gpd.read_file(b+'/tracts_pa.gpkg')
h=h[(h.state=='PA')&(h.status=='OPEN')&h.latitude.notna()&h.longitude.notna()].copy(); ct=t[t.GEOID.str.startswith('42027')].copy()
lat=ct.INTPTLAT.str.replace('+','',regex=False).astype(float).values; lon=ct.INTPTLON.str.replace('+','',regex=False).astype(float).values; geod=Geod(ellps='WGS84')
def near(sub):
 shape=(len(ct),len(sub)); x1,y1,x2,y2=np.broadcast_arrays(lon[:,None],lat[:,None],sub.longitude.values[None,:],sub.latitude.values[None,:]); _,_,ds=geod.inv(x1,y1,x2,y2); ds=np.asarray(ds).reshape(shape); ix=ds.argmin(axis=1); return ds[np.arange(len(ct)),ix]/1000,sub.iloc[ix].reset_index(drop=True)
d1,a=near(h[h.county_fips==42027].reset_index(drop=True)); d2,z=near(h.reset_index(drop=True))
out=pd.DataFrame({'GEOID':ct.GEOID.values,'inside_km':d1,'in_id':a.hospital_id.values,'in_type':a.type.values,'statewide_km':d2,'state_id':z.hospital_id.values,'state_county':z.county.values,'state_type':z.type.values});out['reduction_km']=out.inside_km-out.statewide_km
print(out.sort_values('reduction_km',ascending=False).to_string(index=False)); print('\n',out[['inside_km','statewide_km','reduction_km']].describe(percentiles=[.25,.5,.75,.9]).round(2).to_string()); print('state county tally',out.state_county.value_counts().to_dict()); print('h county',h[h.county_fips==42027][['hospital_id','type','latitude','longitude']].to_string(index=False))