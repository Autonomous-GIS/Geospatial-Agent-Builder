import os,json,pandas as pd
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
for f in ['hospitals.csv','county_population.csv']:
 d=pd.read_csv(base/f)
 print('\n',f,d.shape,list(d.columns))
 print(d.head(3).to_string(index=False))
 print(d.dtypes.to_dict())
geo=json.loads((base/'counties.geojson').read_text())
print('\ngeo keys',geo.keys(),'n',len(geo['features']))
print('properties',geo['features'][0]['properties'])
print('geom',geo['features'][0]['geometry']['type'])