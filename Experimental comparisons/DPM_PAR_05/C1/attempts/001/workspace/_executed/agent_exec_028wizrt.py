import pandas as pd, json
from pathlib import Path
root=Path('/tmp/gis_run_vg21aj75/input')
p=root/'hospitals.csv'
df=pd.read_csv(p, nrows=5)
print(df.columns.tolist()); print(df.to_string(index=False)); print('shape',sum(1 for _ in open(p))-1)
geo=json.load(open(root/'counties.geojson'))
print('geo keys',geo.keys(),'features',len(geo['features']))
print('properties',geo['features'][0]['properties'])
