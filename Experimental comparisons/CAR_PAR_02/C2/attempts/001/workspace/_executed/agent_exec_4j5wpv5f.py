import os,pandas as pd,json
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR'])
p=r/'pm25_daily.csv'
df=pd.read_csv(p,nrows=10)
print(df.to_string(index=False)); print('\ncols',pd.read_csv(p,nrows=0).columns.tolist())
print('geo',json.loads((r/'counties.geojson').read_text())['features'][0].keys())
print(json.loads((r/'counties.geojson').read_text())['features'][0]['properties'])