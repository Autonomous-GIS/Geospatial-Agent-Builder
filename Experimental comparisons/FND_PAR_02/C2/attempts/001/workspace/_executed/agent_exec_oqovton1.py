import os,pathlib,pandas as pd,json
from shapely.geometry import shape,Point
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(D/'hospitals.csv'); fs=json.loads((D/'counties.geojson').read_text())['features']; polys={f['properties']['GEOID']:shape(f['geometry']) for f in fs}; names={f['properties']['GEOID']:f['properties']['NAME'] for f in fs}
az=h[h.state=='AZ']
for r in az.itertuples():
 pt=Point(r.longitude,r.latitude); reported=str(r.county_fips).zfill(5)
 hit=[gid for gid,p in polys.items() if gid.startswith('04') and p.contains(pt)]
 if hit and hit[0]!=reported: print(r.hospital_id,r.name,r.county,reported,r.status,r.beds,'->',hit[0],names[hit[0]])
