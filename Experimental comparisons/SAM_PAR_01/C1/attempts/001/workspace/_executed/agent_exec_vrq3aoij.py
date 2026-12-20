import os, pandas as pd, geopandas as gpd, numpy as np
from scipy.spatial.distance import cdist
from pyproj import CRS
root=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
os.makedirs(out,exist_ok=True)
tracts=gpd.read_file(os.path.join(root,'tracts_fl.gpkg'))
acs=pd.read_csv(os.path.join(root,'acs_fl.csv'),dtype={'GEOID':str})
h=pd.read_csv(os.path.join(root,'hospitals.csv'))
# Filter county from tract source and ACS join by stable 11-digit GEOID.
tracts['GEOID']=tracts.GEOID.astype(str).str.zfill(11)
tr=tracts[(tracts.STATEFP.astype(str).str.zfill(2)=='12') & (tracts.COUNTYFP.astype(str).str.zfill(3)=='086')].copy()
acs['GEOID']=acs.GEOID.astype(str).str.zfill(11)
ac=acs[(acs.state==12)&(acs.county==86)].copy()
assert len(tr)==707 and len(ac)==707
assert set(tr.GEOID)==set(ac.GEOID)
tr=tr.merge(ac[['GEOID','total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']],on='GEOID',how='left',validate='one_to_one')
# Open recorded Florida hospitals; include all listed hospital types, and all counties to allow boundary crossings.
elig=h[(h.state=='FL')&(h.status.astype(str).str.upper()=='OPEN')].copy()
elig=elig.dropna(subset=['latitude','longitude'])
# Project local region to metres. Tract INTPT coordinates are Census internal points.
metric='EPSG:26917'
orig=gpd.GeoDataFrame(tr[['GEOID','INTPTLON','INTPTLAT']].copy(),geometry=gpd.points_from_xy(tr.INTPTLON.astype(float),tr.INTPTLAT.astype(float),crs='EPSG:4326')).to_crs(metric)
dest=gpd.GeoDataFrame(elig.copy(),geometry=gpd.points_from_xy(elig.longitude,elig.latitude,crs='EPSG:4326')).to_crs(metric)
coords_o=np.column_stack([orig.geometry.x,orig.geometry.y]); coords_h=np.column_stack([dest.geometry.x,dest.geometry.y])
d=cdist(coords_o,coords_h)
nearest_idx=np.argmin(d,axis=1); nearest_m=d[np.arange(len(orig)),nearest_idx]
nearest=dest.iloc[nearest_idx].reset_index(drop=True)
pop=pd.to_numeric(tr.total_population_est,errors='coerce').to_numpy()
assert np.isfinite(nearest_m).all() and (nearest_m>=0).all() and len(elig)>0
for km in (5,10):
 tr[f'within_{km}km']=nearest_m<=km*1000
 tr[f'population_within_{km}km_est']=np.where(tr[f'within_{km}km'],pop,0)
tr['nearest_hospital_id']=nearest.hospital_id.to_numpy()
tr['nearest_hospital_name']=nearest.name.to_numpy()
tr['nearest_hospital_type']=nearest.type.to_numpy()
tr['nearest_hospital_county']=nearest.county.to_numpy()
tr['nearest_distance_km']=nearest_m/1000
# concise tract-level output
result=tr[['GEOID','NAMELSAD','total_population_est','nearest_hospital_id','nearest_hospital_name','nearest_hospital_type','nearest_hospital_county','nearest_distance_km','within_5km','population_within_5km_est','within_10km','population_within_10km_est']].copy()
result=result.rename(columns={'NAMELSAD':'tract_name','total_population_est':'population_est'})
result['nearest_distance_km']=result['nearest_distance_km'].round(3)
result.to_csv(os.path.join(out,'miami_access_sensitivity.csv'),index=False)
# metrics for method note
print('origins',len(result),'population',np.nansum(pop),'hospitals_open_FL',len(elig),'hospitals_open_MiamiDade',int(((elig.county_fips==12086)).sum()))
for km in [5,10]:
 mask=result[f'within_{km}km']; covered=result.loc[mask,'population_est'].sum()
 print(km,'tract_count',int(mask.sum()),'tract_share',float(mask.mean()),'population_covered',float(covered),'population_share',float(covered/result.population_est.sum()*100),'median_dist_km',float(result.nearest_distance_km.median()))
print('distance min/max/median',result.nearest_distance_km.min(),result.nearest_distance_km.max(),result.nearest_distance_km.median())
print('unique nearest hospitals',result.nearest_hospital_id.nunique(),'missing pop',result.population_est.isna().sum(),'duplicates GEOID',result.GEOID.duplicated().sum())
print('files',os.path.getsize(os.path.join(out,'miami_access_sensitivity.csv')))
