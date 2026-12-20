import geopandas as gpd, os, json
from pathlib import Path
f=gpd.read_file(Path(os.getenv('AGENT_DATA_DIR'))/'nta_population_brooklyn.gpkg')
print(f[['ntaname','age65_share_pct','total_population_estimate','age65_count_estimate','geography_support']].to_string(index=False))
print('\nmetadata keys/value')
m=json.loads((Path(os.getenv('AGENT_DATA_DIR'))/'nta_population_brooklyn.gpkg.metadata.json').read_text())
for k,v in m.items(): print(k,':',v)
