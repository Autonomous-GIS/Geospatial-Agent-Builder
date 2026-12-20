import os,pandas as pd,numpy as np, geopandas as gpd
from sklearn.neighbors import BallTree
from pyproj import Geod
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv'); tr=gpd.read_file(D+'/tracts_wa.gpkg'); a=pd.read_csv(D+'/acs_wa.csv',dtype={'GEOID':str})
king=tr[(tr.STATEFP.astype(str).str.zfill(2)=='53')&(tr.COUNTYFP.astype(str).str.zfill(3)=='033')].copy(); king=king.merge(a[['GEOID','total_population_est']],on='GEOID',how='left',validate='one_to_one')
openh=h[(h.status.str.strip().str.upper()=='OPEN') & h.latitude.between(-90,90) & h.longitude.between(-180,180)].copy()
print('open rows',len(openh),'ids unique',openh.hospital_id.nunique(),'coords missing',h[['latitude','longitude']].isna().any(axis=1).sum(),'open duplicate coord',openh.duplicated(['latitude','longitude']).sum())
print('King open count by type',h[(h.county_fips==53033)&(h.status=='OPEN')].type.value_counts().to_dict())
# nearest geodesic, radian lat/lon
coords=np.deg2rad(openh[['latitude','longitude']].to_numpy()); origins=np.deg2rad(king[['INTPTLAT','INTPTLON']].astype(float).to_numpy())
tree=BallTree(coords,metric='haversine'); d,idx=tree.query(origins,k=1); km=d[:,0]*6371.0088; nearest=openh.iloc[idx[:,0]].reset_index(drop=True)
king['nearest_km']=km; king['nearest_miles']=km*0.621371; king['nearest_name']=nearest.name if 'name' in nearest else nearest['name'].values; king['nearest_type']=nearest['type'].values
print('tracts/pop',len(king),king.total_population_est.sum(),'missingpop',king.total_population_est.isna().sum())
print(king.nearest_miles.describe(percentiles=[.5,.75,.9,.95,.99]).round(2).to_string())
for threshold in [5,10,15,20,25,30]:
 mask=king.nearest_miles>threshold
 print(threshold,'tracts',int(mask.sum()),'pct',round(100*mask.mean(),1),'pop',int(king.loc[mask,'total_population_est'].sum()),'pop pct',round(100*king.loc[mask,'total_population_est'].sum()/king.total_population_est.sum(),1))
print('longest tracts'); print(king.nlargest(12,'nearest_miles')[['GEOID','NAME','total_population_est','nearest_miles','nearest_name','nearest_type','INTPTLAT','INTPTLON']].to_string(index=False))
# General acute care distances
acute=openh[openh.type.str.upper().eq('GENERAL ACUTE CARE')]; tree2=BallTree(np.deg2rad(acute[['latitude','longitude']].to_numpy()),metric='haversine'); d2,i2=tree2.query(origins,k=1); miles2=d2[:,0]*6371.0088*.621371
print('acute n',len(acute),'summary',pd.Series(miles2).describe(percentiles=[.5,.75,.9,.95,.99]).round(2).to_dict())
for threshold in [10,20]:
 m=miles2>threshold; print('acute',threshold,m.sum(),round(100*m.mean(),1),int(king.loc[m,'total_population_est'].sum()),round(100*king.loc[m,'total_population_est'].sum()/king.total_population_est.sum(),1))
