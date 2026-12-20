import os,pathlib,pandas as pd,json,math
from shapely.geometry import shape, Point
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
h=pd.read_csv(D/'hospitals.csv'); pop=pd.read_csv(D/'county_population.csv')
features=json.loads((D/'counties.geojson').read_text())['features']
polys={f['properties']['GEOID']:shape(f['geometry']) for f in features}
azpop=pop[(pop.state_fips==4)&(pop.state_name=='Arizona')].copy()
az=h[h.state.eq('AZ')].copy()
az['geoid']=az.county_fips.astype(int).astype(str).str.zfill(5)
print('Arizona geography',len(azpop),'polygon matches',sum(str(x).zfill(5) in polys for x in azpop.GEOID))
print('az id duplicate',az.hospital_id.duplicated().sum(),'null coords',az[['latitude','longitude']].isna().any(axis=1).sum())
print('beds negative/fractional',int((az.beds<0).sum()),int(((az.beds.dropna()%1)!=0).sum()),'minmax',az.beds.min(),az.beds.max())
print('open rows',len(az[az.status=='OPEN']),'open missing',az[(az.status=='OPEN')].beds.isna().sum(),'open known sum',az[(az.status=='OPEN')].beds.sum())
print('open bed zero',int((az.loc[az.status=='OPEN','beds']==0).sum()))
# geometrical check against county boundary with same GEOID, plus any AZ polygon containment
mismatch=[]; outside=[]; boundary=[]
for r in az.itertuples():
 pt=Point(r.longitude,r.latitude); gid=str(r.county_fips).zfill(5)
 own=polys.get(gid)
 if own is None or not own.covers(pt): mismatch.append((r.hospital_id,r.county,gid,pt.x,pt.y))
 containing=[k for k in polys if k.startswith('04') and polys[k].contains(pt)]
 if not containing: outside.append(r.hospital_id)
 if own and own.boundary.distance(pt)<1e-8: boundary.append(r.hospital_id)
print('reported county coordinate mismatch',len(mismatch),mismatch[:10])
print('outside all AZ county polygons',len(outside),outside[:10],'boundary',len(boundary))
print('AZ status vals',az.status.unique().tolist())
print('bed nonmissing by type OPEN',az[az.status=='OPEN'].groupby('type').beds.agg(['size','count','sum']).to_dict('index'))
