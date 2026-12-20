import pandas as pd, os
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(r/'hospitals.csv'); p=pd.read_csv(r/'county_population.csv')
f=h[h.state.eq('FL')]
print(f[['county','county_fips','county_name' if 'county_name' in f else 'state']].head(10).to_string(index=False))
print(p[p.state_fips.eq(12)][['GEOID','county_fips','county_name']].head(12).to_string(index=False))
print('fips range',f.county_fips.min(),f.county_fips.max(), 'values',sorted(f.county_fips.unique())[:20])
print('county names with county suffix? sample', sorted(f.county.unique())[:20])