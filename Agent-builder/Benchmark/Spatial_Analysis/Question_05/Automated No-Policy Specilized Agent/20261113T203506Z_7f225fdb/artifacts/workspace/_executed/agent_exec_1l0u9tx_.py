import importlib.util
print({x:bool(importlib.util.find_spec(x)) for x in ['libpysal','esda','spreg','scipy']})
import geopandas as gpd, os
for b in ['brooklyn','queens']:
 g=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],f'nta_population_{b}.gpkg'))
 a=g[g.age65_share_pct.notna() & (g.total_population_estimate>=100)]
 print(b,'eligible',len(a),'including lowpop valid',int((g.age65_share_pct.notna()).sum()),'overall pop sum valid',a.total_population_estimate.sum())