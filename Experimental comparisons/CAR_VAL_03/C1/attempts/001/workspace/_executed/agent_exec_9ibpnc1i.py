import pandas as pd, json, os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
f=root/'pm25_daily.csv'
df=pd.read_csv(f,nrows=8); print(df.to_string()); print('\ncolumns/types',df.dtypes.to_dict())
with open(root/'counties.geojson') as x: g=json.load(x)
print('geojson type/features',g['type'],len(g.get('features',[])))
print('props',g['features'][0]['properties']);print('geom',g['features'][0]['geometry']['type'])
