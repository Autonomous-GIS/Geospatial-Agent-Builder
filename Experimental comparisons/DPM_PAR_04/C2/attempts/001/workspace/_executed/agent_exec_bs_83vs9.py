import pandas as pd, json
from pathlib import Path
root=Path(__import__('os').environ['AGENT_DATA_DIR'])
p=root/'pm25_daily.csv'
df=pd.read_csv(p,nrows=8)
print(df.to_string(index=False)); print('\nCOLS',list(df.columns))
import json
j=json.load(open(root/'counties.geojson')); print(j.keys(),len(j['features'])); print(j['features'][0].keys(),j['features'][0].get('properties'))
