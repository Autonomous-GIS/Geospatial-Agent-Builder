from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'results.csv'
print(p.read_text().splitlines()[:4])
import geopandas as gpd
D=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(D/'tracts_az.gpkg'); pinal=g[(g.STATEFP=='04')&(g.COUNTYFP=='021')]
print(type(pinal.GEOID.iloc[0]),repr(pinal.GEOID.iloc[0]),len(str(pinal.GEOID.iloc[0])))