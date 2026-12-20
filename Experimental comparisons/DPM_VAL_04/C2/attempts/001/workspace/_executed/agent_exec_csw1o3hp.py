import pandas as pd, os, numpy as np
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'acs_az.csv'
df=pd.read_csv(p,dtype={'GEOID':str,'state':str,'county':str,'tract':str})
print(df.shape,df.dtypes.to_dict())
print('nulls',df.isna().sum().to_dict())
print('county values',df.county.value_counts().head(20).to_dict())
for col in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:
 print('\n',col, 'unique special',df[col].value_counts(dropna=False).head(15).to_dict(),'minmax',df[col].min(),df[col].max())
print('duplicate GEOID',df.GEOID.duplicated().sum(),'unique',df.GEOID.nunique())
print(df[df.county.astype(str)=='021'].head())
