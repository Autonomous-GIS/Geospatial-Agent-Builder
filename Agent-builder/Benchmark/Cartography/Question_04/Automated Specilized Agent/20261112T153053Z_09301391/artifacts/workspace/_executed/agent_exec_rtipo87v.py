import geopandas as gpd, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
for fn in ['nta_population_brooklyn.gpkg','neighborhood_map_a.gpkg','neighborhood_map_b.gpkg']:
 g=gpd.read_file(D/fn)
 print('\n',fn, g.crs, g.shape, list(g.columns))
 if 'ntaname' in g: print(g[['nta2020','ntaname','boroname','total_population_estimate','age65_count_estimate','pop_weighted','older_weighted','age65_share_pct']].head(10).to_string(index=False))
 else: print(g[['nta2020','older_resident_share']].sort_values('older_resident_share',ascending=False).head(12).to_string(index=False))