import os,json,pandas as pd
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(root/'hospitals.csv', nrows=5); print(df.to_string()); print(pd.read_csv(root/'hospitals.csv').shape); print(pd.read_csv(root/'hospitals.csv').dtypes)
g=json.load(open(root/'counties.geojson')); print(g.keys(),len(g['features']));
for f in g['features'][:2]: print(f['properties'],f['geometry']['type'])