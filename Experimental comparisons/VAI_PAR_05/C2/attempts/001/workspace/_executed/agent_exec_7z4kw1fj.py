import pandas as pd, numpy as np, os, json
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(r/'hospitals.csv'); p=pd.read_csv(r/'county_population.csv')
f=h[h.state.eq('FL')].copy(); pf=p[p.state_fips.eq(12)].copy()
print('FL facilities',len(f),'statuses',f.status.value_counts(dropna=False).to_dict(),'types',f.type.value_counts().to_dict())
print('beds',f.beds.describe().to_dict(),'missing',f.beds.isna().sum(),'negative',(f.beds<0).sum(),'zero',(f.beds==0).sum(),'fractional',((f.beds.notna())&(f.beds%1!=0)).sum())
print('facility ids duplicate',f.hospital_id.duplicated().sum(),'exact rows dup',f.duplicated().sum())
print('county keys unmatched hospitals',sorted(set(f.county_fips)-set(pf.county_fips)))
print('pop county count',len(pf),'population',pf.population_2024.sum(),'duplicate county keys',pf.county_fips.duplicated().sum())
print('geog match?')
features=json.load(open(r/'counties.geojson'))['features']
gkeys={int(x['properties']['GEOID']) for x in features}
print(len(gkeys),len(set(pf.GEOID)),len(set(pf.GEOID)&gkeys), 'FL geo count',sum(str(x['properties']['GEOID']).startswith('12') for x in features))
print('status beds overview')
print(f.groupby('status').beds.agg(['size','count','sum']).to_string())
print('unknown by county sample')
print(f[f.beds.isna()].groupby(['county_fips','county']).size().sort_values(ascending=False).head(15).to_string())
print('Florida counties no facilities',len(set(pf.county_fips)-set(f.county_fips)),sorted(set(pf.county_fips)-set(f.county_fips)))