import pandas as pd, json, os
from shapely.geometry import shape, Point
from shapely.prepared import prep
D=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(os.path.join(D,'hospitals.csv'),dtype=str,keep_default_na=False)
g=json.load(open(os.path.join(D,'counties.geojson')))
features={f['properties']['GEOID']:shape(f['geometry']) for f in g['features']}
print('county found', '12011' in features, 'features',len(features))
sub=df[(df.state=='FL')&(df.county_fips=='12011')]
for _,r in sub.iterrows(): print(r.hospital_id, r.name, r.status, r.latitude,r.longitude,r.beds,r.type)
