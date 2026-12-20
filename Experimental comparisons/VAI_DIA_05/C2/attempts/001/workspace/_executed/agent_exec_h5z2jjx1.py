import os,pandas as pd,json
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
f=p/'pm25_daily.csv'
df=pd.read_csv(f,nrows=5)
print(df.to_string(index=False)); print('\ncolumns',pd.read_csv(f,nrows=0).columns.tolist())
with open(p/'counties.geojson') as x: g=json.load(x)
print('features',len(g['features'])); print(g['features'][0]['properties'])