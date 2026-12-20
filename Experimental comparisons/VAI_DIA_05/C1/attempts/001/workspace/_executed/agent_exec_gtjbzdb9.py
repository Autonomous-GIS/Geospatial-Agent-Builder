import pandas as pd, json, os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(exist_ok=True)
f=base/'pm25_daily.csv'
df=pd.read_csv(f,nrows=8)
print(df.to_string(index=False)); print('columns',df.columns.tolist())
g=json.load(open(base/'counties.geojson'))
print('features',len(g['features']))
for ft in g['features'][:2]: print(ft['properties'])
