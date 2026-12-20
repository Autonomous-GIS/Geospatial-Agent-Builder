import pandas as pd, json, os
from shapely.geometry import shape, Point
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(os.path.join(D,'hospitals.csv')); geo=json.load(open(os.path.join(D,'counties.geojson')))
# build county polygons PA
polys={f['properties']['GEOID']:shape(f['geometry']) for f in geo['features'] if f['properties']['STATEFP']=='42'}
pa=h[h.state=='PA'].copy(); matches=[]
for _,r in pa.iterrows():
 p=Point(r.longitude,r.latitude); inside=[k for k,g in polys.items() if g.covers(p)]
 matches.append(inside)
pa['spatial_fips']=[x[0] if len(x)==1 else (';'.join(x) if x else '') for x in matches]
pa['reported_fips']=pa.county_fips.astype(int).astype(str)
mis=pa[pa.spatial_fips != pa.reported_fips]
print('PA total',len(pa),'mismatch',len(mis),'unassigned',sum(pa.spatial_fips==''),'multi',sum(pa.spatial_fips.str.contains(';')))
print(mis[['hospital_id','county','reported_fips','spatial_fips','latitude','longitude','beds','status']].to_string(index=False))