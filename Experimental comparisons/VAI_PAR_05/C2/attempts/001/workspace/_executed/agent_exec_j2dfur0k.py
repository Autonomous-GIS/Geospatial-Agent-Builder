import os,json,pandas as pd
from pathlib import Path
from shapely.geometry import shape,Point
r=Path(os.environ['AGENT_DATA_DIR']);h=pd.read_csv(r/'hospitals.csv');f=h[h.state.eq('FL')]; g=json.load(open(r/'counties.geojson')); geos={int(z['properties']['GEOID']):(z['properties']['NAME'],shape(z['geometry'])) for z in g['features'] if str(z['properties']['GEOID']).startswith('12')}
for z in f[f.hospital_id.isin([81532026,33932958])].itertuples():
 pt=Point(z.longitude,z.latitude); print(z.hospital_id,z.county,z.county_fips)
 print(sorted([(geom.distance(pt), key, name, geom.covers(pt)) for key,(name,geom) in geos.items()])[:5])