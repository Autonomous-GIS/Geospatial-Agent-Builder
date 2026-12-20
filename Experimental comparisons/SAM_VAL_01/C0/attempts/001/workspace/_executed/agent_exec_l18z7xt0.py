import pandas as pd, geopandas as gpd, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(p/'acs_wa.csv',dtype={'GEOID':str}); g=gpd.read_file(p/'tracts_wa.gpkg',columns=['GEOID','INTPTLAT'])
k=a[a.GEOID.str.startswith('53033')].merge(g,on='GEOID')
print(k.loc[k.poverty_universe_est<=0,['GEOID','NAME','poverty_universe_est','below_poverty_est','median_household_income_usd_est']].to_string(index=False))