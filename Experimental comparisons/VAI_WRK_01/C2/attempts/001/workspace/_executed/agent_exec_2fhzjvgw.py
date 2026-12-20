import os,pathlib,pandas as pd,numpy as np, geopandas as gpd
from pyproj import Geod
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
csv=pd.read_csv(w/'travis_health_geography.csv',dtype={'GEOID':str,'nearest_open_acute_hospital_id':str})
tr=gpd.read_file(root/'tracts_tx.gpkg',where="STATEFP = '48' AND COUNTYFP = '453'")
tr['GEOID']=tr.GEOID.astype(str).str.zfill(11)
a=pd.read_csv(root/'acs_tx.csv',dtype={'GEOID':str}); a['GEOID']=a.GEOID.astype(str).str.zfill(11); a=a[a.GEOID.str.startswith('48453')]
h=pd.read_csv(root/'hospitals.csv',dtype={'hospital_id':str}); h['latitude']=pd.to_numeric(h.latitude,errors='coerce'); h['longitude']=pd.to_numeric(h.longitude,errors='coerce')
fac=h[(h.state=='TX')&(h.status=='OPEN')&h.type.isin(['GENERAL ACUTE CARE','CRITICAL ACCESS'])].copy()
assert len(tr)==290 and len(a)==290 and len(fac)==443
# Independently recalc directly per tract to guard row-order/joins and broadcast procedure.
geod=Geod(ellps='WGS84'); dcalc=[]; idcalc=[]
for r in tr.itertuples():
 _,_,dm=geod.inv(np.repeat(float(r.INTPTLON),len(fac)),np.repeat(float(r.INTPTLAT),len(fac)),fac.longitude.to_numpy(),fac.latitude.to_numpy())
 j=int(np.argmin(dm)); dcalc.append(dm[j]/1609.344); idcalc.append(fac.iloc[j].hospital_id)
r=pd.DataFrame({'GEOID':tr.GEOID,'d':dcalc,'id':idcalc}).merge(csv[['GEOID','nearest_hospital_distance_miles_geodesic','nearest_open_acute_hospital_id']],on='GEOID',validate='one_to_one')
print('independent distance max abs discrepancy mi',np.abs(r.d-r.nearest_hospital_distance_miles_geodesic).max(),'IDs exact',int((r.id.astype(str)==r.nearest_open_acute_hospital_id.astype(str)).sum()),'/',len(r))
print('GEOID alignment pop exact',csv.merge(a[['GEOID','total_population_est']],on='GEOID',validate='one_to_one').eval('population_est == total_population_est').all())
# independently check reported distribution based on CSV
x=csv.nearest_hospital_distance_miles_geodesic.to_numpy(); p=csv.population_est.to_numpy()
print('stats mean',x.mean(),'med',np.median(x),'q25 q75 q90 q95',np.quantile(x,[.25,.75,.9,.95]),'weighted mean',np.average(x,weights=p),'over10%',p[x>10].sum()/p.sum())
print('outside count/share/pct',int((csv.nearest_hospital_county.str.lower()!='travis').sum()),int((csv.nearest_hospital_county.str.lower()!='travis').sum())/len(csv),csv.loc[csv.nearest_hospital_county.str.lower()!='travis','population_est'].sum())
# geodesic implementation tiny actual test: equatorial 1deg longitude ~111.319 km; same point 0. nearest choice
_,_,d=geod.inv([0,0],[0,0],[0,1],[0,0]); print('geodesic tiny distances km',np.array(d)/1000)
print('artifact files',[(f.name,f.stat().st_size) for f in [w/'travis_health_geography.csv',w/'assessment.md']])