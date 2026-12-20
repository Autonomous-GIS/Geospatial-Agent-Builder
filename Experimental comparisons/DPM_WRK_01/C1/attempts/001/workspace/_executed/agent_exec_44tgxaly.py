import os,pandas as pd,json
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(r/'hospitals.csv'); p=pd.read_csv(r/'county_population.csv',dtype={'GEOID':str}); g=json.load(open(r/'counties.geojson'))
tx=h[h.state.eq('TX')]
print('dupe hospital ids',tx.hospital_id.duplicated().sum(),'unique counties fips',tx.county_fips.nunique(),'fips state-prefix failures',sum(~tx.county_fips.astype(str).str.zfill(5).str.startswith('48')))
print('categories status',tx.status.value_counts(dropna=False).to_dict())
print('types',tx.type.value_counts(dropna=False).to_dict())
print('trauma',tx.trauma.value_counts(dropna=False).to_dict())
print('helipad',tx.helipad.value_counts(dropna=False).to_dict())
print('beds available',tx.beds.notna().sum(),'open bed sum',tx.loc[tx.status.eq('OPEN'),'beds'].sum(),'staff nonnull',tx.staff.notna().sum())
p_tx=p[p.state_name.eq('Texas')].copy(); fset=set(p_tx.GEOID)
hf=set(tx.county_fips.astype(int).astype(str).str.zfill(5)); print('hospital fips not in pop', sorted(hf-fset)[:20],len(hf-fset)); print('counties no hospitals',len(fset-hf))
features=[x for x in g['features'] if x['properties'].get('STATEFP')=='48']; print('geo tx',len(features)); print('geo FIPS missing population?',set(x['properties']['GEOID'] for x in features)-fset)
try:
 import geopandas as gpd; print('gpd',gpd.__version__)
except Exception as e: print(e)
