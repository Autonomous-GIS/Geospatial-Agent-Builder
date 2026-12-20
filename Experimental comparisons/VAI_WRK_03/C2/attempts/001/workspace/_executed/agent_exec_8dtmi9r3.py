import os,json,pandas as pd
from shapely.geometry import shape,Point
root=os.environ['AGENT_DATA_DIR']; g=json.load(open(root+'/counties.geojson'))
# indexed features by statefips countyfips
features=[]
for x in g['features']:
 p=x['properties']; features.append((str(p.get('GEOID')),p.get('NAME'),shape(x['geometry'])))
print('geo features',len(features))
h=pd.read_csv(root+'/hospitals.csv'); pa=h[h.state.eq('PA')].copy()
# point polygon exact, derive one containing
for i,r in pa.iterrows():
 pt=Point(r.longitude,r.latitude)
 hits=[(geoid,name) for geoid,name,poly in features if poly.contains(pt)]
 if len(hits)==1:
  pa.loc[i,'spatial_geoid']=hits[0][0];pa.loc[i,'spatial_county']=hits[0][1]
 elif len(hits)>1:
  pa.loc[i,'spatial_geoid']='MULTI';pa.loc[i,'spatial_county']='MULTI'
 else:
  # try covers
  hits=[(geoid,name) for geoid,name,poly in features if poly.covers(pt)]
  if len(hits)==1: pa.loc[i,'spatial_geoid']=hits[0][0];pa.loc[i,'spatial_county']=hits[0][1]
  else: pa.loc[i,'spatial_geoid']='';pa.loc[i,'spatial_county']='OUTSIDE'
pa['reported_geoid']=pa.county_fips.astype(int).astype(str).str.zfill(5)
mis=pa[(pa.reported_geoid != pa.spatial_geoid)]
print('PA',len(pa),'mismatch count',len(mis),'outside',sum(pa.spatial_county=='OUTSIDE'))
print(mis[['hospital_id','name','county','county_fips','latitude','longitude','beds','status','reported_geoid','spatial_geoid','spatial_county']].to_string(index=False))