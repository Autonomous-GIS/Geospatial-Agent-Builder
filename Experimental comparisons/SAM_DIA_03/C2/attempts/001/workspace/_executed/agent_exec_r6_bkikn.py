import os, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
from pyproj import Geod
p=Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(p/'hospitals.csv'); t=gpd.read_file(p/'tracts_pa.gpkg')
cent=t[t.GEOID.str.startswith('42027')].copy()
cent['orig_lon']=pd.to_numeric(cent.INTPTLON); cent['orig_lat']=pd.to_numeric(cent.INTPTLAT)
pa=h[(h.state=='PA')&(h.status=='OPEN')].copy(); pa['county_fips']=pd.to_numeric(pa.county_fips,errors='coerce')
county=pa[pa.county_fips==42027]
geod=Geod(ellps='WGS84')
def distmat(orig, dest):
 out=[]
 for _,o in orig.iterrows():
  _,_,d=geod.inv(np.full(len(dest),o.orig_lon),np.full(len(dest),o.orig_lat),dest.longitude.to_numpy(),dest.latitude.to_numpy())
  out.append(d/1000)
 return np.array(out)
Dpa=distmat(cent,pa); Dc=distmat(cent,county)
ip=Dpa.argmin(axis=1); ic=Dc.argmin(axis=1)
cent['pa_dist_km']=Dpa[np.arange(len(cent)),ip]; cent['inside_dist_km']=Dc[np.arange(len(cent)),ic]
cent['pa_i']=ip; cent['in_i']=ic
cent['delta_km']=cent.inside_dist_km-cent.pa_dist_km
cent['pa_id']=pa.iloc[ip].hospital_id.to_numpy(); cent['pa_county']=pa.iloc[ip].county.to_numpy(); cent['pa_type']=pa.iloc[ip].type.to_numpy()
cent['in_id']=county.iloc[ic].hospital_id.to_numpy(); cent['in_type']=county.iloc[ic].type.to_numpy()
print('tracts',len(cent),'all vs inside distance stats')
print(cent[['inside_dist_km','pa_dist_km','delta_km']].describe(percentiles=[.25,.5,.75,.9,.95]).round(2).to_string())
print('state nearest outside counts',cent.pa_county.value_counts().to_dict())
print('nearest in county types',cent.in_type.value_counts().to_dict())
print('pa nearest types',cent.pa_type.value_counts().to_dict())
print('tracts with outside nearest',sum(cent.pa_county!='Centre'))
print('max changes')
print(cent.sort_values('delta_km',ascending=False)[['GEOID','inside_dist_km','pa_dist_km','delta_km','in_id','in_type','pa_id','pa_county','pa_type']].head(12).to_string(index=False))
print('all cross-border nearest by count',cent[cent.pa_county!='Centre'].groupby(['pa_county','pa_id','pa_type']).size().sort_values(ascending=False).to_dict())
# Check facility coordinates bounds PA rows 
print('bad coord pa open', pa[~pa.latitude.between(39,43) | ~pa.longitude.between(-81,-74)][['hospital_id','latitude','longitude']].to_dict('records'))
