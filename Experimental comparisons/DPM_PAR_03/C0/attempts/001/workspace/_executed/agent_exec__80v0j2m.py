import pandas as pd, geopandas as gpd,os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']);a=pd.read_csv(D/'acs_az.csv',dtype=str);g=gpd.read_file(D/'tracts_az.gpkg',layer='tracts')
print('unique both',a.GEOID.nunique(),g.GEOID.nunique(),'intersection',len(set(a.GEOID)&set(g.GEOID)),'unmatched ACS',len(set(a.GEOID)-set(g.GEOID)),'geo',len(set(g.GEOID)-set(a.GEOID)))
print('component formats', (('04'+a.county+a.tract)==a.GEOID).all(), ((g.STATEFP+g.COUNTYFP+g.TRACTCE)==g.GEOID).all())
print('Pinal incomes missing',a.loc[a.county=='021','median_household_income_usd_est'].isna().sum())
