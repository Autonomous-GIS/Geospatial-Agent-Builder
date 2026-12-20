import os, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
from pyproj import Geod
from scipy.stats import spearmanr
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE']); W.mkdir(parents=True,exist_ok=True)
t=gpd.read_file(D/'tracts_az.gpkg'); t=t[(t.STATEFP.astype(str).str.zfill(2)=='04')&(t.COUNTYFP.astype(str).str.zfill(3)=='013')].copy()
assert len(t)==t.GEOID.nunique()==1009
t['lat']=pd.to_numeric(t.INTPTLAT,errors='coerce');t['lon']=pd.to_numeric(t.INTPTLON,errors='coerce')
assert t[['lat','lon']].notna().all().all()
pts=gpd.GeoSeries(gpd.points_from_xy(t.lon,t.lat),crs='EPSG:4326',index=t.index)
assert all(g.covers(p) for g,p in zip(t.geometry,pts))
h=pd.read_csv(D/'hospitals.csv');h['latitude']=pd.to_numeric(h.latitude,errors='coerce');h['longitude']=pd.to_numeric(h.longitude,errors='coerce')
az=h[(h.state=='AZ')&(h.status=='OPEN')&h.latitude.between(31,37)&h.longitude.between(-115,-108)].copy();acute=az[az.type=='GENERAL ACUTE CARE'].copy()
assert len(az)==135 and len(acute)==72 and not h.hospital_id.duplicated().any()
geod=Geod(ellps='WGS84')
def km(origins,fac):
 lon1,lon2=np.meshgrid(origins.lon.to_numpy(),fac.longitude.to_numpy(),indexing='ij')
 lat1,lat2=np.meshgrid(origins.lat.to_numpy(),fac.latitude.to_numpy(),indexing='ij')
 return geod.inv(lon1.ravel(),lat1.ravel(),lon2.ravel(),lat2.ravel())[2].reshape(len(origins),len(fac))/1000
Da=km(t,az); Dg=km(t,acute); ia=Da.argmin(1); ig=Dg.argmin(1)
out=pd.DataFrame({'GEOID':t.GEOID.astype(str).values,'tract_name':t.NAMELSAD.values,
 'nearest_open_hospital_all_types_km':Da.min(1),'nearest_open_hospital_id_all_types':az.iloc[ia].hospital_id.astype(str).to_numpy(),
 'nearest_open_general_acute_km':Dg.min(1),'nearest_open_general_acute_hospital_id':acute.iloc[ig].hospital_id.astype(str).to_numpy(),
 'open_hospitals_all_types_within_10km':(Da<=10).sum(1),'open_hospitals_all_types_within_20km':(Da<=20).sum(1),'open_hospitals_all_types_within_30km':(Da<=30).sum(1),
 'open_general_acute_hospitals_within_10km':(Dg<=10).sum(1),'open_general_acute_hospitals_within_20km':(Dg<=20).sum(1),'open_general_acute_hospitals_within_30km':(Dg<=30).sum(1)})
out['review_rank_nearest_open_all_types']=out.nearest_open_hospital_all_types_km.rank(method='min',ascending=False).astype(int)
out['review_rank_nearest_open_general_acute']=out.nearest_open_general_acute_km.rank(method='min',ascending=False).astype(int)
out['review_rank_fewest_open_all_types_within_30km']=out.open_hospitals_all_types_within_30km.rank(method='min',ascending=True).astype(int)
out['review_rank_fewest_general_acute_within_30km']=out.open_general_acute_hospitals_within_30km.rank(method='min',ascending=True).astype(int)
for c in [c for c in out if c.endswith('_km')]:out[c]=out[c].round(3)
out=out.sort_values('GEOID').reset_index(drop=True); path=W/'maricopa_indicator_comparison.csv';out.to_csv(path,index=False)
print('counts tracts/open AZ/open acute AZ',len(t),len(az),len(acute))
for c in ['nearest_open_hospital_all_types_km','nearest_open_general_acute_km']:
 x=out[c];print(c,'min median p90 max',*[round(float(v),2) for v in [x.min(),x.median(),x.quantile(.9),x.max()]])
for c in ['open_hospitals_all_types_within_10km','open_hospitals_all_types_within_30km','open_general_acute_hospitals_within_30km']:
 print(c,'zeros',int((out[c]==0).sum()),'median',float(out[c].median()),'min/max',int(out[c].min()),int(out[c].max()))
print('rank correlation all vs acute',round(float(spearmanr(out.nearest_open_hospital_all_types_km,out.nearest_open_general_acute_km).statistic),3),'rank-different',int((out.review_rank_nearest_open_all_types!=out.review_rank_nearest_open_general_acute).sum()))
print(out.nlargest(10,'nearest_open_hospital_all_types_km')[['GEOID','nearest_open_hospital_all_types_km','nearest_open_general_acute_km','open_hospitals_all_types_within_30km']].to_string(index=False))
print('file',path.stat().st_size)
