import pandas as pd,os
from pathlib import Path
a=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'acs_az.csv',dtype=str)
p=a[a.county=='021'].copy()
for c in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:
 p[c]=pd.to_numeric(p[c],errors='coerce')
print(p[p.median_household_income_usd_est.isna()][['NAME','GEOID']].to_string(index=False))
print('bad poverty counts', ((p.below_poverty_est>p.poverty_universe_est)|(p.poverty_universe_est>p.total_population_est)).sum())
print('pops total',p.total_population_est.sum(),'income missing',p.median_household_income_usd_est.isna().sum())
# names from geo for integer tracts
import geopandas as gpd
g=gpd.read_file(Path(os.environ['AGENT_DATA_DIR'])/'tracts_az.gpkg'); print(g[g.COUNTYFP=='021'].shape)
