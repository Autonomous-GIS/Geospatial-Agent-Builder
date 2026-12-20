import pandas as pd, json
from pathlib import Path
root=Path('/tmp/gis_run_hayxiu0j/input'); df=pd.read_csv(root/'hospitals.csv')
b=df[(df.state.eq('FL')) & (df.county.str.upper().eq('BROWARD'))]
print('Broward rows',len(b)); print(b.to_string(index=False)); print('\nCounty combinations:',df[df.state.eq('FL')].county.value_counts().head(20).to_dict())
print('\nStatus',b.status.value_counts(dropna=False).to_dict()); print('types',b.type.value_counts(dropna=False).to_dict()); print('nulls',b.isna().sum().to_dict()); print('IDs dup',b.hospital_id.duplicated().sum())
with open(root/'counties.geojson') as f: g=json.load(f)
print('geojson type/features',g.get('type'),len(g.get('features',[]))); print(g['features'][0]['properties'])
