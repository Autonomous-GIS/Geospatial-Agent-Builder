import os,pandas as pd,geopandas as gpd
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(p/'acs_tx.csv',dtype={'GEOID':'string'}); g=gpd.read_file(p/'tracts_tx.gpkg',where="COUNTYFP = '453'"); g.GEOID=g.GEOID.astype('string'); m=g.merge(a[['GEOID','poverty_universe_est','below_poverty_est']],on='GEOID',validate='one_to_one')
z=m[m.poverty_universe_est<=0]
print('n zero/neg denom',len(z)); print(z[['GEOID','NAME','poverty_universe_est','below_poverty_est']].to_string(index=False))
print('min denom',m.poverty_universe_est.min(),'max below rate', (m.below_poverty_est/m.poverty_universe_est.replace(0,float('nan'))).max())