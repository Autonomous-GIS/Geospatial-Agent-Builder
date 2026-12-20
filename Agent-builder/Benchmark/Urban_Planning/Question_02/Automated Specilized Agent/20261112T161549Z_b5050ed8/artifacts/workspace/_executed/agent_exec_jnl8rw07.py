import os, geopandas as gpd, numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
p=gpd.read_file(D/'bronx_housing_population_allocated.gpkg');e=gpd.read_file(D/'bronx_housing_equal_nta_allocated.gpkg');g=gpd.read_file(D/'nta_bronx.gpkg')
max_rel=0.; max_abs=0.; max_bound=0.; n_gt_1e10=0
for _,r in g.iterrows():
 k=r.nta2020; bg=r.geometry
 for layer in [p,e]:
  h=layer.loc[layer.nta2020==k].geometry.iloc[0]
  u=bg.union(h).area
  rel=bg.symmetric_difference(h).area/u if u else 0
  max_rel=max(max_rel,rel); max_abs=max(max_abs,bg.symmetric_difference(h).area)
  max_bound=max(max_bound,max(abs(a-b) for a,b in zip(bg.bounds,h.bounds)))
  n_gt_1e10 += rel>1e-10
print({'max_relative_symmetric_difference':max_rel,'max_absolute_symmetric_difference_deg2':max_abs,'max_bounds_coordinate_difference_deg':max_bound,'count_pair_rel_diff_gt_1e-10':n_gt_1e10})
