import os, geopandas as gpd, pandas as pd
from pathlib import Path
from libpysal.weights import Queen
root=Path(os.environ['AGENT_DATA_DIR']); parts=[gpd.read_file(f) for f in sorted(root.glob('nta_population_*.gpkg'))]
g=pd.concat(parts,ignore_index=True); g=g[g.age65_share_pct.notna()].reset_index(drop=True)
w=Queen.from_dataframe(g,silence_warnings=True,use_index=False)
cross=[]
for i,js in w.neighbors.items():
 for j in js:
  if i<j and g.iloc[i].boroname!=g.iloc[j].boroname:
   cross.append((g.iloc[i].ntaname,g.iloc[i].boroname,g.iloc[j].ntaname,g.iloc[j].boroname))
print('cross borough adjacencies',cross)
print('components',w.n_components)
