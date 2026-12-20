import geopandas as gpd,pandas as pd,numpy as np,os, inspect
from pathlib import Path
from libpysal.weights import Queen
from esda import Moran, Moran_Local
root=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(root/'tracts_wa.gpkg');d=pd.read_csv(root/'acs_wa.csv',dtype={'GEOID':str})
g['GEOID']=g.GEOID.astype(str).str.zfill(11)
k=g[(g.STATEFP.astype(str).str.zfill(2)=='53')&(g.COUNTYFP.astype(str).str.zfill(3)=='033')].copy()
k=k.merge(d[['GEOID','total_population_est','poverty_universe_est','below_poverty_est','median_household_income_usd_est']],on='GEOID',how='left',validate='one_to_one').sort_values('GEOID').reset_index(drop=True)
print('zeros denominator rows')
print(k.loc[k.poverty_universe_est.eq(0),['GEOID','NAME','total_population_est','poverty_universe_est','below_poverty_est']].to_string(index=False))
print('counts below>universe', (k.below_poverty_est>k.poverty_universe_est).sum(), 'negative',((k.below_poverty_est<0)|(k.poverty_universe_est<0)).sum())
print('range denominator',k.poverty_universe_est.describe().to_dict())
print('signatures',inspect.signature(Queen.from_dataframe),inspect.signature(Moran),inspect.signature(Moran_Local))
