import pandas as pd, geopandas as gpd, json, os
from pathlib import Path
b=Path(os.environ['AGENT_DATA_DIR'])
# counties features
j=json.load(open(b/'counties.geojson'))
print('counties keys',j.keys(),'n',len(j['features']))
for f in j['features']:
 p=f['properties']
 if 'Travis' in str(p): print(p)
acs=pd.read_csv(b/'acs_tx.csv',dtype={'GEOID':str,'state':str,'county':str,'tract':str})
print('acs rows',len(acs),'GEOID example',acs.GEOID.str.len().value_counts().to_dict())
print('travis acs',acs[acs.GEOID.str.startswith('48453')].shape, acs[acs.GEOID.str.startswith('48453')][['GEOID','NAME','poverty_universe_est','below_poverty_est','total_population_est']].head().to_string(index=False))
h=pd.read_csv(b/'hospitals.csv')
print('hospital rows',len(h),'state counts',h.state.value_counts().head().to_dict())
print('TX statuses',h[h.state=='TX'].status.value_counts(dropna=False).to_dict())
print('Travis county matches',h[(h.state=='TX') & h.county.astype(str).str.contains('Travis',case=False,na=False)].shape)
print(h[(h.state=='TX') & h.county.astype(str).str.contains('Travis',case=False,na=False)].groupby(['county','status']).size().to_string())
