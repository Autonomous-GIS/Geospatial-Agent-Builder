import os,pandas as pd, geopandas as gpd, numpy as np
from pyproj import Geod
b=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(b+'/hospitals.csv'); t=gpd.read_file(b+'/tracts_pa.gpkg')
h=h[(h.state=='PA')&(h.status=='OPEN')&h.latitude.notna()&h.longitude.notna()].copy()
ct=t[t.GEOID.str.startswith('42027')].copy()
print('tracts',len(ct),'PA hospitals',len(h),'county hospitals',sum(h.county_fips==42027))
geod=Geod(ellps='WGS84')
lat=ct.INTPTLAT.str.replace('+','',regex=False).astype(float).values; lon=ct.INTPTLON.str.replace('+','',regex=False).astype(float).values

def near(sub):
 az1,az2,dist=geod.inv(lon[:,None],lat[:,None],sub.longitude.values[None,:],sub.latitude.values[None,:]); ix=dist.argmin(axis=1); return dist[np.arange(len(ct)),ix]/1000,sub.iloc[ix].reset_index(drop=True)
d1,a=near(h[h.county_fips==42027]); d2,best=near(h)
out=pd.DataFrame({'GEOID':ct.GEOID.values,'internal_lat':lat,'internal_lon':lon,'inside_km':d1,'in_id':a.hospital_id.values,'in_name':a.name.values,'in_type':a.type.values,'statewide_km':d2,'state_id':best.hospital_id.values,'state_name':best.name.values,'state_county':best.county.values,'state_type':best.type.values})
out['reduction_km']=out.inside_km-out.statewide_km
print(out.sort_values('reduction_km',ascending=False).to_string(index=False))
print(out[['inside_km','statewide_km','reduction_km']].describe(percentiles=[.25,.5,.75,.9]).to_string())
print('State nearest county tally',out.state_county.value_counts().to_dict()); print('types county',h[h.county_fips==42027].type.value_counts().to_dict())