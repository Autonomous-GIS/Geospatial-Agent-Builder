import os, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
from pyproj import Geod
from scipy.stats import spearmanr
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE']); W.mkdir(parents=True,exist_ok=True)
tracts=gpd.read_file(D/'tracts_az.gpkg')
tracts=tracts[(tracts.STATEFP.astype(str).str.zfill(2)=='04')&(tracts.COUNTYFP.astype(str).str.zfill(3)=='013')].copy()
assert len(tracts)==tracts.GEOID.nunique()==1009
tracts['lat']=pd.to_numeric(tracts.INTPTLAT,errors='coerce'); tracts['lon']=pd.to_numeric(tracts.INTPTLON,errors='coerce')
assert tracts[['lat','lon']].notna().all().all()
pts=gpd.GeoSeries(gpd.points_from_xy(tracts.lon,tracts.lat),crs='EPSG:4326',index=tracts.index)
inside=np.array([g.covers(p) for g,p in zip(tracts.geometry,pts)]); assert inside.all()
h=pd.read_csv(D/'hospitals.csv'); h['latitude']=pd.to_numeric(h.latitude,errors='coerce'); h['longitude']=pd.to_numeric(h.longitude,errors='coerce')
az=h[(h.state=='AZ')&(h.status=='OPEN')&h.latitude.between(31,37)&h.longitude.between(-115,-108)].copy()
acute=az[az.type=='GENERAL ACUTE CARE'].copy()
assert len(az)==135 and len(acute)==72 and not h.hospital_id.duplicated().any()
geod=Geod(ellps='WGS84')
def pairwise_km(origins,facilities):
 _,_,m=geod.inv(origins.lon.to_numpy()[:,None],origins.lat.to_numpy()[:,None],facilities.longitude.to_numpy()[None,:],facilities.latitude.to_numpy()[None,:])
 return np.asarray(m)/1000
Dall=pairwise_km(tracts,az); Dacute=pairwise_km(tracts,acute)
ia=Dall.argmin(axis=1); ig=Dacute.argmin(axis=1)
out=pd.DataFrame({
 'GEOID':tracts.GEOID.astype(str).values,'tract_name':tracts.NAMELSAD.values,
 'nearest_open_hospital_all_types_km':Dall.min(axis=1),'nearest_open_hospital_id_all_types':az.iloc[ia].hospital_id.astype(str).to_numpy(),
 'nearest_open_general_acute_km':Dacute.min(axis=1),'nearest_open_general_acute_hospital_id':acute.iloc[ig].hospital_id.astype(str).to_numpy(),
 'open_hospitals_all_types_within_10km':(Dall<=10).sum(axis=1),'open_hospitals_all_types_within_20km':(Dall<=20).sum(axis=1),'open_hospitals_all_types_within_30km':(Dall<=30).sum(axis=1),
 'open_general_acute_hospitals_within_10km':(Dacute<=10).sum(axis=1),'open_general_acute_hospitals_within_20km':(Dacute<=20).sum(axis=1),'open_general_acute_hospitals_within_30km':(Dacute<=30).sum(axis=1)})
out['review_rank_nearest_open_all_types']=out.nearest_open_hospital_all_types_km.rank(method='min',ascending=False).astype(int)
out['review_rank_nearest_open_general_acute']=out.nearest_open_general_acute_km.rank(method='min',ascending=False).astype(int)
out['review_rank_fewest_open_all_types_within_30km']=out.open_hospitals_all_types_within_30km.rank(method='min',ascending=True).astype(int)
out['review_rank_fewest_general_acute_within_30km']=out.open_general_acute_hospitals_within_30km.rank(method='min',ascending=True).astype(int)
for c in [x for x in out.columns if x.endswith('_km')]: out[c]=out[c].round(3)
out=out.sort_values('GEOID').reset_index(drop=True)
path=W/'maricopa_indicator_comparison.csv'; out.to_csv(path,index=False)
print('counts',len(tracts),len(az),len(acute))
for col in ['nearest_open_hospital_all_types_km','nearest_open_general_acute_km']:
 x=out[col]; print(col, 'min med p90 max',*[round(float(v),2) for v in [x.min(),x.median(),x.quantile(.9),x.max()]])
for c in ['open_hospitals_all_types_within_10km','open_hospitals_all_types_within_30km','open_general_acute_hospitals_within_30km']:
 print(c,'zeros',int((out[c]==0).sum()),'median',float(out[c].median()),'min/max',int(out[c].min()),int(out[c].max()))
print('spearman',spearmanr(out.nearest_open_hospital_all_types_km,out.nearest_open_general_acute_km).statistic)
print('furthest tracts')
print(out.nlargest(10,'nearest_open_hospital_all_types_km')[['GEOID','nearest_open_hospital_all_types_km','nearest_open_general_acute_km','open_hospitals_all_types_within_30km']].to_string(index=False))
print('acute rank differences', (out.review_rank_nearest_open_all_types != out.review_rank_nearest_open_general_acute).sum())
print('size',path.stat().st_size)
