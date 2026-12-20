import pandas as pd, os, json
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
df=pd.read_csv(p,nrows=5)
print(df.dtypes.to_string()); print(df.to_string(index=False))
g=Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'
data=json.loads(g.read_text()); print(data.keys(), len(data.get('features',[]))); print(data['features'][0].keys()); print(data['features'][0]['properties'])
