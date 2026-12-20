import pandas as pd, json, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
df=pd.read_csv(p,nrows=8,dtype=str)
print(df.to_string(index=False)); print('\ncolumns',df.columns.tolist())
print('counties json:')
g=json.load(open(Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'))
print(g.keys(),len(g['features']),g['features'][0]['properties'],g['features'][0]['geometry']['type'])