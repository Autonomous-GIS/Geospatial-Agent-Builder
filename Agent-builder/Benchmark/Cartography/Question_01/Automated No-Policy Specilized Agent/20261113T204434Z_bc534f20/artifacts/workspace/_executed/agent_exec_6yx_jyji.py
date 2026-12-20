import geopandas as gpd, numpy as np, os, json
from pathlib import Path
p=Path(os.getenv('AGENT_DATA_DIR'))/'nta_population_brooklyn.gpkg'
g=gpd.read_file(p)
calc=100*g.age65_count_estimate/g.total_population_estimate
m=g.age65_share_pct.notna() & calc.notna()
print('max absolute discrepancy percentage points',float((calc[m]-g.loc[m,'age65_share_pct']).abs().max()))
print('records',int(m.sum()),'invalid geometries',int((~g.geometry.is_valid).sum()),'empty',int(g.geometry.is_empty.sum()))
print('unmapped names',g.loc[g.age65_share_pct.isna(),'ntaname'].tolist())
