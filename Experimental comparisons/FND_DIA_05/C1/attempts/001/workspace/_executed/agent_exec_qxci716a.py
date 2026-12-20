import pandas as pd, os, json
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']);
p=D/'pm25_daily.csv'
df=pd.read_csv(p,nrows=10)
print(df.columns.tolist()); print(df.to_string(index=False)); print('geojson')
g=json.load(open(D/'counties.geojson')); print(g.keys(),len(g['features'])); print(g['features'][0].keys(),g['features'][0].get('properties'))