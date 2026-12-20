import pandas as pd, json, os
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR'])
for f in ['hospitals.csv','county_population.csv']:
 d=pd.read_csv(r/f); print('\n',f,d.shape); print(d.dtypes.to_string()); print(d.head(5).to_string(index=False)); print('nulls',d.isna().sum().to_dict())
geo=json.loads((r/'counties.geojson').read_text()); print('\ngeo type',geo.get('type'),'features',len(geo.get('features',[]))); print('first props',geo['features'][0]['properties']); print('geom',geo['features'][0]['geometry']['type'])