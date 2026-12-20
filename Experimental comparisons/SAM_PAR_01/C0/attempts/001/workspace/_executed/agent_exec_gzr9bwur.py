import os, pandas as pd, geopandas as gpd, numpy as np
from pyproj import Geod
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
tracts=gpd.read_file(base/'tracts_fl.gpkg')
# County's FIPS is state 12 + county 086; use string-prefix test to avoid dtype ambiguities.
t=tracts[tracts['GEOID'].astype(str).str.startswith('12086')].copy()
h=pd.read_csv(base/'hospitals.csv',dtype={'county_fips':str})
h=h[(h.county_fips=='12086') & (h.status.astype(str).str.upper()=='OPEN')].copy()
# Ensure valid point records before calculating geodesic distances.
h=h[h.latitude.between(-90,90)&h.longitude.between(-180,180)].copy()
lat=t['INTPTLAT'].astype(float).to_numpy(); lon=t['INTPTLON'].astype(float).to_numpy()
hlat=h.latitude.astype(float).to_numpy(); hlon=h.longitude.astype(float).to_numpy()
geod=Geod(ellps='WGS84')
# Array shape: tracts x facilities. Geod.inv returns meters.
LON=np.broadcast_to(lon[:,None],(len(t),len(h))); LAT=np.broadcast_to(lat[:,None],(len(t),len(h)))
HLON=np.broadcast_to(hlon[None,:],(len(t),len(h))); HLAT=np.broadcast_to(hlat[None,:],(len(t),len(h)))
_,_,meters=geod.inv(LON,LAT,HLON,HLAT); miles=meters/1609.344
idx=np.argmin(miles,axis=1); nearest=miles[np.arange(len(t)),idx]
# preserve hospital identifiers as strings; output nearest record attributes
near=h.iloc[idx].reset_index(drop=True)
res=pd.DataFrame({
 'GEOID':t.GEOID.astype(str).to_numpy(),
 'tract_name':t.NAMELSAD.astype(str).to_numpy(),
 'tract_internal_point_lat':lat,
 'tract_internal_point_lon':lon,
 'nearest_hospital_id':near.hospital_id.astype(str).to_numpy(),
 'nearest_hospital_name':near.name.fillna('').astype(str).to_numpy(),
 'nearest_hospital_type':near.type.fillna('').astype(str).to_numpy(),
 'nearest_hospital_distance_mi':nearest,
 'nearest_hospital_distance_km':nearest*1.609344,
 'open_hospitals_within_5mi':(miles<=5).sum(axis=1),
 'within_5mi':nearest<=5,
 'open_hospitals_within_10mi':(miles<=10).sum(axis=1),
 'within_10mi':nearest<=10,
})
res=res.sort_values('GEOID').reset_index(drop=True)
# Make booleans consistently legible in CSV.
res.to_csv(out/'miami_access_sensitivity.csv',index=False,float_format='%.6f')
summary={
 'tracts':len(res),'open_facilities':len(h),'unique_open_facility_ids':h.hospital_id.nunique(),
 'within_5mi_tracts':int(res.within_5mi.sum()),'within_5mi_pct':100*res.within_5mi.mean(),
 'within_10mi_tracts':int(res.within_10mi.sum()),'within_10mi_pct':100*res.within_10mi.mean(),
 'nearest_min_mi':float(res.nearest_hospital_distance_mi.min()),'nearest_median_mi':float(res.nearest_hospital_distance_mi.median()),
 'nearest_max_mi':float(res.nearest_hospital_distance_mi.max()),
 'outside_10mi_geoid':res.loc[~res.within_10mi,'GEOID'].tolist(),
}
print(summary)
print('output rows',len(pd.read_csv(out/'miami_access_sensitivity.csv')),'bytes',(out/'miami_access_sensitivity.csv').stat().st_size)
