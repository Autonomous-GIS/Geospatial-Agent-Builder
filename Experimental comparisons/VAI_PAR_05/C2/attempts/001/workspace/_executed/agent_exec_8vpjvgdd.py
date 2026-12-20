import os, json, pandas as pd
from pathlib import Path
from shapely.geometry import shape, Point
r=Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(r/'hospitals.csv'); f=h[h.state.eq('FL')]
g=json.load(open(r/'counties.geojson'))
fl={int(x['properties']['GEOID']):shape(x['geometry']) for x in g['features'] if str(x['properties']['GEOID']).startswith('12')}
miss=[]
for z in f.itertuples():
 geom=fl.get(int(z.county_fips)); pt=Point(z.longitude,z.latitude)
 if geom is None or not geom.covers(pt): miss.append((z.hospital_id,z.county,z.county_fips,z.latitude,z.longitude, 'no geom' if geom is None else geom.distance(pt)))
print('coordinate containment failures',len(miss),miss[:10])