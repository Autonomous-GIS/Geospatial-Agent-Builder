# Deterministic tie-break by ascending facility ID; regenerate output using same local inputs.
import os,pandas as pd,geopandas as gpd,numpy as np
from scipy.spatial.distance import cdist
root=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
t=gpd.read_file(os.path.join(root,'tracts_fl.gpkg')); t['GEOID']=t.GEOID.astype(str).str.zfill(11)
t=t[(t.STATEFP.astype(str).str.zfill(2)=='12')&(t.COUNTYFP.astype(str).str.zfill(3)=='086')].copy()
a=pd.read_csv(os.path.join(root,'acs_fl.csv'),dtype={'GEOID':str});a['GEOID']=a.GEOID.str.zfill(11)
a=a[(a.state==12)&(a.county==86)]
t=t.merge(a[['GEOID','total_population_est']],on='GEOID',validate='one_to_one')
h=pd.read_csv(os.path.join(root,'hospitals.csv'))
h=h[(h.state=='FL')&(h.status.str.upper()=='OPEN')].dropna(subset=['latitude','longitude']).sort_values('hospital_id').copy()
o=gpd.GeoDataFrame(t,geometry=gpd.points_from_xy(t.INTPTLON.astype(float),t.INTPTLAT.astype(float),crs=4326)).to_crs(26917)
dest=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude,crs=4326)).to_crs(26917)
D=cdist(np.c_[o.geometry.x,o.geometry.y],np.c_[dest.geometry.x,dest.geometry.y]); ix=D.argmin(axis=1); dm=D[np.arange(len(o)),ix]; nh=dest.iloc[ix]
r=pd.DataFrame({'GEOID':t.GEOID,'tract_name':t.NAMELSAD,'population_est':t.total_population_est,'nearest_hospital_id':nh.hospital_id.to_numpy(),'nearest_hospital_name':nh.name.to_numpy(),'nearest_hospital_type':nh.type.to_numpy(),'nearest_hospital_county':nh.county.to_numpy(),'nearest_distance_km':np.round(dm/1000,3)})
for km in [5,10]:
 r[f'within_{km}km']=dm<=km*1000
 r[f'population_within_{km}km_est']=np.where(r[f'within_{km}km'],r.population_est,0)
r.to_csv(os.path.join(out,'miami_access_sensitivity.csv'),index=False)
# Build methods with empirical summary
p=r.population_est.sum()
metrics={}
for km in [5,10]:
 m=r[f'within_{km}km']; cov=r.loc[m,'population_est'].sum()
 metrics[km]=(int(m.sum()),float(cov),100*cov/p,int((~m).sum()),float(r.loc[~m,'population_est'].sum()))
print(metrics, 'totalpop',p,'distance max geoid',r.loc[r.nearest_distance_km.idxmax(),['GEOID','nearest_distance_km']].to_dict())