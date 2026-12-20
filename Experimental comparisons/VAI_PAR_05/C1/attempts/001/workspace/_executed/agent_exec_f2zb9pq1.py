import os, pandas as pd
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
h=pd.read_csv(p/'hospitals.csv'); pop=pd.read_csv(p/'county_population.csv')
fl=h[h.state.eq('FL')]
print('pop Florida',pop[pop.state_fips.eq(12)].shape, pop[pop.state_fips.eq(12)].population_2024.sum())
print('FIPS duplicate hospital ids',fl.hospital_id.duplicated().sum(),'fips missing pop',set(fl.county_fips)-set(pop[pop.state_fips.eq(12)].GEOID))
print('by type',fl.groupby('type').agg(n=('hospital_id','size'),unknown=('beds',lambda x:x.isna().sum()),known_beds=('beds','sum')).to_string())
print('statewide pop',pop[pop.state_fips.eq(12)].population_2024.sum())
