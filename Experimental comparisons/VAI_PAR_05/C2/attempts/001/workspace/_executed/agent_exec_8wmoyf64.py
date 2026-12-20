import pandas as pd, numpy as np, os
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(r/'hospitals.csv'); p=pd.read_csv(r/'county_population.csv')
f=h[h.state.eq('FL')]; pf=p[p.state_fips.eq(12)].copy();
print('join missing',set(f.county_fips)-set(pf.GEOID),set(pf.GEOID)-set(f.county_fips))
print('missing capacities',f[f.beds.isna()][['name','county','county_fips','status','type']].to_string(index=False))
print('state median mean',f.beds.median(),f.beds.mean())
