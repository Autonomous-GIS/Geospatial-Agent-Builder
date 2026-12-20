import pandas as pd, json, os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
f=base/'pm25_daily.csv'
df=pd.read_csv(f,nrows=8)
print(df.columns.tolist()); print(df.to_string(index=False)); print('\ngeojson start')
g=json.loads((base/'counties.geojson').read_text())
print(g.keys(),len(g.get('features',[])))
for feat in g['features'][:2]: print(feat['properties'])
