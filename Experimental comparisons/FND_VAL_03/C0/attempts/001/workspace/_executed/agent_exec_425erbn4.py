import pandas as pd, json, os, numpy as np
from shapely.geometry import shape, Point
from shapely.ops import transform
from pyproj import Transformer
from collections import defaultdict
base=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
h=pd.read_csv(base+'/hospitals.csv'); pop=pd.read_csv(base+'/county_population.csv',dtype={'GEOID':str})
gj=json.load(open(base+'/counties.geojson'))
# EPSG:26949 Arizona Central, meters
tr=Transformer.from_crs('EPSG:4326','EPSG:26949',always_xy=True).transform
counties={}
for f in gj['features']:
 pr=f['properties']; geoid=str(pr.get('GEOID', f.get('id',''))).zfill(5)
 if geoid.startswith('04'):
  counties[geoid]=transform(tr,shape(f['geometry']))
print(len(counties),sorted(counties)[:3],pop[pop.GEOID.str.startswith('04')].shape)
# population map
azpop=pop[pop.GEOID.str.startswith('04')].copy(); azpop['county_fips']=azpop.GEOID.str[-3:]
az=h[h.state.astype(str).str.upper().eq('AZ')].copy()
az['lat']=pd.to_numeric(az.latitude,errors='coerce');az['lon']=pd.to_numeric(az.longitude,errors='coerce');
az['beds']=pd.to_numeric(az.beds,errors='coerce')
azop=az[az.status.astype(str).str.upper().eq('OPEN')].copy()
azop['point']= [transform(tr,Point(x,y)) if pd.notna(x) and pd.notna(y) else None for x,y in zip(azop.lon,azop.lat)]
print('AZ counties',len(counties),'population',len(azpop),'hosp',len(azop),'coords missing',azop.point.isna().sum(),'unique IDs',azop.hospital_id.nunique())
# distances
D={}
for ix,row in azop.iterrows():
 p=row.point
 D[row.hospital_id]={fips: (p.distance(geom.boundary) if p is not None else np.nan) for fips,geom in counties.items()}
for threshold in [10000,20000]:
 ass=[(hid, fips, dist) for hid,dd in D.items() for fips,dist in dd.items() if pd.notna(dist) and dist <= threshold]
 print(threshold, 'assignment tuples',len(ass),'unique hosp',len(set(a[0] for a in ass)), 'multi',sum(1 for hid in set(a[0] for a in ass) if sum(a[0]==hid for a in ass)>1))
