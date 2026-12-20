import os,pathlib,pandas as pd
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
cp=pd.read_csv(p/'county_population.csv',dtype={'GEOID':str})
print(cp[cp.GEOID=='48453'].to_string(index=False))
# methods available
import importlib.util
for x in ['geopandas','pyproj','shapely','numpy','scipy']:
 print(x, bool(importlib.util.find_spec(x)))
