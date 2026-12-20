import geopandas as gpd, os, pandas as pd
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'tracts_az.gpkg'
g=gpd.read_file(p, layer='tracts')
print(g.shape, g.crs, g.geom_type.value_counts().to_dict()); print(g.columns.tolist()); print(g.head(3).drop(columns='geometry').to_string(index=False)); print('bounds',g.total_bounds)
for c in g.columns:
 if c!='geometry':
  print('\n',c,'dtype',g[c].dtype,'nunique',g[c].nunique(dropna=True),'nulls',g[c].isna().sum(),'sample',g[c].dropna().astype(str).unique()[:12])
