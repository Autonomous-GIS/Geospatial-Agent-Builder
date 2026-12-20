import json,os
from shapely.geometry import shape,Point
j=json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
for f in j['features']:
 if f['properties']['GEOID'] in ['12011','12086']:
  c=int(f['properties']['COUNTYFP']); d=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')) if False else None
  print(f['properties']['GEOID'], shape(f['geometry']).bounds)
