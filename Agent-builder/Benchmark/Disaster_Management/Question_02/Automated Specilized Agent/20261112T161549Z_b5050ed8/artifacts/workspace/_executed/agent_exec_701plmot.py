import geopandas as gpd, pandas as pd, os, json
from pathlib import Path
from shapely.ops import unary_union
base=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
# Independent overlay-based recalculation, separate from per-tract intersection loop.
tr=gpd.read_file(base/'lancaster_2020_population_tracts.gpkg').to_crs('EPSG:26918')[['GEOID','P1_001N','geometry']]
z=gpd.read_file(ws/'flood_zone_comparison.gpkg')
for _,zr in z.iterrows():
 sub=tr.copy(); sub['zone']=zr.zone
 # overlay each tract with selected zone; sum exact intersect-area share
 sub['geometry']=sub.geometry.intersection(zr.geometry)
 sub=sub[~sub.geometry.is_empty].copy()
 sub['area_fraction']=sub.geometry.area / tr.set_index('GEOID').loc[sub.GEOID,'geometry'].area.to_numpy()
 sub['pop_est']=pd.to_numeric(sub.P1_001N).to_numpy()*sub.area_fraction
 print(zr.zone,'independent overlay pop',sub.pop_est.sum(),'tract pieces',len(sub),'tracts',sub.GEOID.nunique(),'frac max',sub.area_fraction.max())
# Recompute exclusive added population directly from spatial difference
sens=z[z.zone=='sensitivity'].geometry.iloc[0]
rec=z[z.zone=='reconstructed'].geometry.iloc[0]
add=sens.difference(rec)
land=[]
for _,r in tr.iterrows():
 a=r.geometry.intersection(add).area
 if a>0: land.append((r.GEOID, float(r.P1_001N)*a/r.geometry.area))
print('independent sensitivity-only estimate',sum(v for _,v in land),'breakdown',land)
