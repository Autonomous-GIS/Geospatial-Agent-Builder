import os, pandas as pd, geopandas as gpd
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); df=pd.read_csv(base/'acs_wa.csv',dtype='string')
g=gpd.read_file(base/'tracts_wa.gpkg', layer='tracts')
print('csv rows',len(df),'unique geoid',df.GEOID.nunique(),'null geoids',df.GEOID.isna().sum(),'dups',df.GEOID.duplicated().sum())
print('counties',df.county.value_counts().sort_index().to_dict())
print('name/sample King',df[df.county.eq('033')].head(3).to_string(index=False))
print('king rows',sum(df.county.eq('033')),'tracts layer county 033',sum(g.COUNTYFP.eq('033')))
cols=['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']
for c in cols:
 s=df[c]; print('\n',c,'null',s.isna().sum(),'non-null unique',s.nunique(),'top',s.value_counts(dropna=False).head(12).to_dict())
print('full csv ranges')
for c in cols:
 s=pd.to_numeric(df[c],errors='coerce'); print(c,'minmax',s.min(),s.max(),'nonnumeric',int(s.isna().sum()))
