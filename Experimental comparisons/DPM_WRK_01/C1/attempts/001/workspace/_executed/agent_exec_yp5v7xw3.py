import os,pandas as pd,json
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR'])
for f in ['hospitals.csv','county_population.csv']:
 d=pd.read_csv(r/f)
 print('\n',f,d.shape, d.dtypes.to_dict())
 print(d.head(4).to_string(index=False))
 print('nulls',d.isna().sum().to_dict())
g=json.load(open(r/'counties.geojson'))
print('\ngeo type/features',g.get('type'),len(g.get('features',[])))
print('props keys',g['features'][0]['properties'].keys())
print('props sample',g['features'][0]['properties'])
