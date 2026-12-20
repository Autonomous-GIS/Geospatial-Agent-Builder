import geopandas as gpd,pandas as pd,os
from pathlib import Path
b=Path(os.environ['AGENT_DATA_DIR']);t=gpd.read_file(b/'tracts_az.gpkg');a=pd.read_csv(b/'acs_az.csv',dtype={'GEOID':str});p=t[t.COUNTYFP=='021'].merge(a,on='GEOID',suffixes=('_shape','_acs'))
print(p[['GEOID','total_population_est','poverty_universe_est','below_poverty_est']].isna().sum())
print(p[p.poverty_universe_est.eq(0)][['GEOID','NAME_shape','total_population_est','poverty_universe_est','below_poverty_est']].to_string(index=False))