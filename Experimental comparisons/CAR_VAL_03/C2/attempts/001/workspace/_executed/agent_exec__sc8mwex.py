import pandas as pd, json
from pathlib import Path
root=Path(__import__('os').environ['AGENT_DATA_DIR'])
p=root/'pm25_daily.csv'
df=pd.read_csv(p,nrows=8)
print(df.columns.tolist()); print(df.to_string(index=False));
print('county geojson head:')
g=json.loads((root/'counties.geojson').read_text())
print(g.get('type'), g.get('crs'),len(g.get('features',[])))
for f in g.get('features',[])[:2]: print(f['properties'], f['geometry']['type'])