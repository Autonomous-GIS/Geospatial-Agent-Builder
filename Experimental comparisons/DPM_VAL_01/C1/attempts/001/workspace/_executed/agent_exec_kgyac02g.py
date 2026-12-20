import os,pandas as pd,geopandas as gpd,numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(D/'acs_fl.csv',dtype='string')
for c in ['total_population_est','poverty_universe_est','below_poverty_est','median_household_income_usd_est']:
 v=pd.to_numeric(a[c],errors='coerce'); print(c,'fractional',int((v.notna()&((v-v.round()).abs()>1e-9)).sum()),'min',v.min(),'max',v.max())
county=a.NAME.str.extract(r'; (.+) County; Florida$')[0]
tmp=pd.DataFrame({'county_code':a.county,'county_name':county})
print('county code->multi names',tmp.groupby('county_code').county_name.nunique().gt(1).sum(),'unique codes',tmp.county_code.nunique(),'unique names',tmp.county_name.nunique())
print('name null',county.isna().sum())
