import pandas as pd, os, json, math
from shapely.geometry import shape,Point
D=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(os.path.join(D,'hospitals.csv'),dtype=str,keep_default_na=False)
sel=df[(df.state=='FL')&(df.county_fips=='12011')&(df.status=='OPEN')]
geom=shape(next(f['geometry'] for f in json.load(open(os.path.join(D,'counties.geojson')))['features'] if f['properties']['GEOID']=='12011'))
issues=[]
for _,r in sel.iterrows():
 try: lat=float(r.latitude); lon=float(r.longitude); valid=-90<=lat<=90 and -180<=lon<=180
 except: valid=False; lat=lon=None
 within=geom.covers(Point(lon,lat)) if valid else False
 try: bed=float(r.beds); bvalid=bed>0 and bed.is_integer()
 except: bed=None;bvalid=False
 if not valid or not within or not bvalid: issues.append((r.hospital_id,r.name,r.latitude,r.longitude,r.beds,within,bvalid))
print('selected',len(sel),'beds sum',pd.to_numeric(sel.beds,errors='coerce').sum(),'beds missing',sum(sel.beds==''),'invalid coord',sum(~sel.latitude.astype(bool)),'issues',issues)
print('id dupes selected',sel.hospital_id.duplicated().sum(),'all duplicates',df.hospital_id.duplicated().sum())
print('county text discrepancies',df[(df.state=='FL')&(df.county_fips=='12011')][['county']].value_counts().to_dict())
print('all county file FIPS',len([f for f in json.load(open(os.path.join(D,'counties.geojson')))['features'] if f['properties']['GEOID']=='12011']))