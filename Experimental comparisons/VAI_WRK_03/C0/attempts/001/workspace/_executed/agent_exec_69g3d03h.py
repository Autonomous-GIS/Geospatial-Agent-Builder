import pandas as pd,json
from shapely.geometry import shape,Point
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv'); g=json.load(open(D+'/counties.geojson'))
features=g['features'];
# inspect GEOID conversion, PA county polygons
pa={f['properties']['GEOID']:shape(f['geometry']) for f in features if f['properties'].get('STATEFP')=='42'}
print(len(pa), [(k,v.bounds) for k,v in pa.items() if k=='42027'])
# records whose claimed Centre or coord lies Centre
for _,r in h[h.state=='PA'].iterrows():
 claimed=str(int(r.county_fips)).zfill(5) if pd.notna(r.county_fips) else ''
 loc=next((k for k,poly in pa.items() if poly.covers(Point(r.longitude,r.latitude))),None)
 if claimed=='42027' or loc=='42027': print(r.hospital_id,r.name,r.county,claimed,r.latitude,r.longitude,r.beds,r.type,r.status,'point',loc)
