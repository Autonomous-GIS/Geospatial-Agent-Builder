import geopandas as gpd, os
from pathlib import Path
from collections import defaultdict,Counter
D=Path(os.environ['AGENT_DATA_DIR']); k=gpd.read_file(D/'roads_wa.gpkg',layer='roads'); k=k[k.county_geoid=='53033'].reset_index(drop=True)
coord=defaultdict(set)
for i,g in enumerate(k.geometry):
 c=list(g.coords); coord[tuple(c[0])].add(i); coord[tuple(c[-1])].add(i)
mult={p:s for p,s in coord.items() if len(s)>=2}
print('distinct-feature shared coord count',len(mult),'incidences',sum(map(len,mult.values())),'features',len(set.union(*mult.values())),'coords degree3plus',sum(len(s)>=3 for s in mult.values()),'pairs',sum(len(s)*(len(s)-1)//2 for s in mult.values()))
# duplicate geometry stats both clipped inside and outside for unique-normalized set
import shapely
kp=k.to_crs(2926); poly=gpd.read_file(Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'); p=poly[poly.GEOID=='53033'].to_crs(2926).geometry.iloc[0]
from collections import defaultdict
groups=defaultdict(list)
for i,g in enumerate(k.geometry):groups[shapely.normalize(g).wkb].append(i)
excess=0; raw_ex=0
for inds in groups.values():
 if len(inds)>1:
  excess+=(len(inds)-1)*shapely.length(kp.geometry.iloc[inds[0]])
  raw_ex += (len(inds)-1)*shapely.length(shapely.intersection(kp.geometry.iloc[inds[0]],p))
print('duplicate excess full mi',excess/5280,'clipped county mi',raw_ex/5280)
