import os, pandas as pd, geopandas as gpd, json, importlib.metadata as md
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(root/'acs_fl.csv',dtype={'GEOID':'string','state':'string','county':'string','tract':'string'})
g=gpd.read_file(root/'tracts_fl.gpkg')
print('csv shape',df.shape,'geo shape',g.shape)
print('counties',df.county.value_counts(dropna=False).sort_index().to_dict())
print('state values',df.state.unique().tolist())
print('income dtype',df.median_household_income_usd_est.dtype,'missing',df.median_household_income_usd_est.isna().sum())
print(df.median_household_income_usd_est.describe(percentiles=[.1,.25,.5,.75,.9]).to_string())
print('non-numeric income examples',df[pd.to_numeric(df.median_household_income_usd_est,errors='coerce').isna()].head(10).to_string(index=False))
mi=df[df.county=='086']
print('Miami county rows',len(mi),'income missing',mi.median_household_income_usd_est.isna().sum(),'duplicate IDs',mi.GEOID.duplicated().sum())
print('Miami names sample',mi[['NAME','GEOID','median_household_income_usd_est']].head().to_string(index=False))
print('geometry count by county',g.GEOID.str.slice(2,5).value_counts().to_dict())
print('versions', {x:md.version(x) for x in ['geopandas','pandas','numpy','matplotlib','mapclassify'] if __import__('importlib').util.find_spec(x)})