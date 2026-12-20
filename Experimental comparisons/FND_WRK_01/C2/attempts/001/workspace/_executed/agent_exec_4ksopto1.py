import geopandas as gpd,pandas as pd,os
from pathlib import Path
out=Path(os.environ['AGENT_WORKSPACE'])
c=pd.read_csv(out/'monitored_counties_2024.csv',dtype={'county_fips':str})
g=gpd.read_file(out/'monitored_counties_2024.gpkg')
print(c[['county_fips','county_name']].to_string(index=False));print(g[['county_fips','county_name','rank_peak_daily_mean']].to_string(index=False));print(g.dtypes[['county_fips','geoid']])