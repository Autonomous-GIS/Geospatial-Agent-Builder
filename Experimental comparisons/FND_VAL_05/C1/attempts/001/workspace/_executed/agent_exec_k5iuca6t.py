import os,pandas as pd,numpy as np,geopandas as gpd
from sklearn.neighbors import BallTree
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv'); tr=gpd.read_file(D+'/tracts_wa.gpkg');
k=tr[(tr.STATEFP.astype(str).str.zfill(2)=='53')&(tr.COUNTYFP.astype(str).str.zfill(3)=='033')].copy()
h['county_fips']=pd.to_numeric(h.county_fips,errors='coerce').astype('Int64')
ho=h[h.status.str.strip().str.upper().eq('OPEN')].copy(); coords=np.deg2rad(ho[['latitude','longitude']].to_numpy()); oo=np.deg2rad(k[['INTPTLAT','INTPTLON']].astype(float).to_numpy()); d,ii=BallTree(coords,metric='haversine').query(oo,k=1); nearest=ho.iloc[ii[:,0]]
print(pd.DataFrame({'geoid':k.GEOID.values,'miles':d[:,0]*6371.0088*.621371,'nearid':nearest.hospital_id.values,'nearcounty':nearest.county.values,'nearfips':nearest.county_fips.values,'type':nearest.type.values}).sort_values('miles',ascending=False).head(10).to_string(index=False))
# county-in-boundary point check
counties=gpd.read_file(D+'/counties.geojson'); kc=counties[counties.GEOID.astype(str).str.zfill(5)=='53033'].to_crs(4326); pts=gpd.GeoDataFrame(h[(h.county_fips==53033)&h.status.eq('OPEN')],geometry=gpd.points_from_xy(h[(h.county_fips==53033)&h.status.eq('OPEN')].longitude,h[(h.county_fips==53033)&h.status.eq('OPEN')].latitude),crs=4326); print('within',pts.geometry.within(kc.geometry.iloc[0]).sum(),'/',len(pts),'not',pts.loc[~pts.geometry.within(kc.geometry.iloc[0]),['hospital_id','latitude','longitude','type']].to_dict('records'))