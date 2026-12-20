import pandas as pd, geopandas as gpd, pathlib, os
from pyproj import Geod
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); t=gpd.read_file(D/'tracts_pa.gpkg'); a=pd.read_csv(D/'acs_pa.csv',dtype={'GEOID':str}); h=pd.read_csv(D/'hospitals.csv')
c=t[(t.STATEFP.astype(str).str.zfill(2)=='42')&(t.COUNTYFP.astype(str).str.zfill(3)=='027')].copy(); c['GEOID']=c.GEOID.astype(str).str.zfill(11)
a['GEOID']=a.GEOID.astype(str).str.zfill(11); a['total_population_est']=pd.to_numeric(a.total_population_est,errors='coerce')
c=c.merge(a[['GEOID','total_population_est']],on='GEOID',how='left',validate='one_to_one')
openh=h[h.status.astype(str).str.strip().str.upper().eq('OPEN')].copy(); openh['latitude']=pd.to_numeric(openh.latitude,errors='coerce'); openh['longitude']=pd.to_numeric(openh.longitude,errors='coerce'); openh=openh.dropna(subset=['latitude','longitude'])
geod=Geod(ellps='WGS84'); pairs=[]
for _,tr in c.iterrows():
 lat=float(str(tr.INTPTLAT).replace('+','')); lon=float(str(tr.INTPTLON).replace('+',''))
 az1,az2,dist=geod.inv([lon]*len(openh),[lat]*len(openh),openh.longitude.to_numpy(),openh.latitude.to_numpy())
 for idx,d in zip(openh.index,dist):
  if d <= 10000:
   hh=openh.loc[idx]
   pairs.append({'GEOID':tr.GEOID,'hospital_id':hh.hospital_id,'name':hh['name'],'county':hh.county,'distance_km':d/1000})
p=pd.DataFrame(pairs)
print('tracts',len(c),'population',c.total_population_est.sum(),'open facilities',len(openh),'pairs',len(p),'matched tracts',p.GEOID.nunique() if len(p) else 0,'unmatched',len(c)-p.GEOID.nunique())
print('hospital IDs dup',h.hospital_id.duplicated().sum(),'OPEN IDs dup',openh.hospital_id.duplicated().sum(),'ACS null',c.total_population_est.isna().sum())
print('counts distribution',p.groupby('GEOID').size().value_counts().sort_index().to_dict())
print(p.sort_values(['GEOID','distance_km']).to_string(index=False))