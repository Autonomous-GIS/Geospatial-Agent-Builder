import pandas as pd,json,os
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR'])
p=pd.read_csv(r/'county_population.csv',dtype={'GEOID':str,'state_fips':str,'county_fips':str}); h=pd.read_csv(r/'hospitals.csv',dtype={'county_fips':str});
print(p.state_name.value_counts().to_string()); print('geo states',pd.Series([x['properties']['STATEFP'] for x in json.loads((r/'counties.geojson').read_text())['features']]).value_counts().to_dict())
print('hospital states',h.state.value_counts().to_string());
print('TX pop',p[p.state_name.str.casefold()=='texas'].shape, p[p.state_name.str.casefold()=='texas'].head().to_string(index=False)); print('TX hospitals',h[h.state=='TX'].shape); print(h[h.state=='TX'].head(4).to_string(index=False))