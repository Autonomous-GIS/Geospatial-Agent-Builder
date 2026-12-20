import pandas as pd, geopandas as gpd, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(p/'acs_wa.csv',dtype=str,keep_default_na=False); g=gpd.read_file(p/'tracts_wa.gpkg')
j=g[g.COUNTYFP.eq('033')][['GEOID','NAME','NAMELSAD','STATEFP','COUNTYFP','TRACTCE','ALAND','AWATER','INTPTLAT','INTPTLON']].merge(d[d.county.eq('033')],on='GEOID',validate='one_to_one',suffixes=('_geo','_acs'))
print('NAME mismatch', (j.NAME_geo != j.NAME_acs).sum()); print(j.loc[j.NAME_geo != j.NAME_acs,['GEOID','NAME_geo','NAME_acs']].head(10).to_string(index=False))
print('250001 count', (j.median_household_income_usd_est=='250001.0').sum(), 'max', j.median_household_income_usd_est.max())