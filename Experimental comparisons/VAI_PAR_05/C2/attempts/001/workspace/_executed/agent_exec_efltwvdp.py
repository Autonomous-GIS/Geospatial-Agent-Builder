import pandas as pd, os, json
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
for f in ['hospitals.csv','county_population.csv']:
 df=pd.read_csv(root/f)
 print('\n',f,df.shape,df.dtypes.to_dict())
 print(df.head(5).to_string(index=False))
 print('nulls',df.isna().sum().to_dict())
 print('unique fields')
 for c in df.columns:
  if df[c].nunique()<30: print(c,df[c].value_counts(dropna=False).to_dict())

j=json.load(open(root/'counties.geojson'))
print('geojson',j.keys(),len(j['features']))
print(j['features'][0].keys(),j['features'][0]['properties'])