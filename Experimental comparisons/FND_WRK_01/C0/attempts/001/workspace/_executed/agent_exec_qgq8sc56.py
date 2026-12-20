from pathlib import Path
import os,pandas as pd,geopandas as gpd
out=Path(os.environ['AGENT_WORKSPACE']); c=pd.read_csv(out/'monitored_counties_2024.csv'); g=gpd.read_file(out/'monitored_counties_2024.gpkg')
print(list(zip(c[['rank','county_geoid']].values.tolist(),g[['rank','county_geoid']].values.tolist())))
print(g.columns.tolist())