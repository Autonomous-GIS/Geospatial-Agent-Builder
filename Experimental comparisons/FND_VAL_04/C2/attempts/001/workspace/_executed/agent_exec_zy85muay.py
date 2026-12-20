import os, geopandas as gpd, pandas as pd, numpy as np
from pathlib import Path
from shapely.geometry import LineString,MultiLineString,GeometryCollection
from pyproj import CRS
root=Path(os.environ['AGENT_DATA_DIR']); crs='EPSG:32610'
c=gpd.read_file(root/'counties.geojson'); c=c[c.GEOID.astype(str)=='53033'].to_crs(crs).geometry.iloc[0]
r=gpd.read_file(root/'roads_wa.gpkg',bbox=(-122.70,46.95,-120.90,47.90)).to_crs(crs)
def ps(g):
 if g is None or g.is_empty:return []
 if isinstance(g,LineString):return [g] if g.length>0 else []
 if isinstance(g,MultiLineString):return [x for x in g.geoms if x.length>0]
 if isinstance(g,GeometryCollection):return sum((ps(q) for q in g.geoms),[])
 return []
clips=[]; rec=[]
for i,g in enumerate(r.geometry.array):
 p=ps(g.intersection(c)) if g is not None else []
 if p:
  geom=p[0] if len(p)==1 else __import__('shapely').union_all(p)
  clips.append((i,geom,sum(x.length for x in p)/1000))
ids=r.LINEARID.astype(str)
by={}
for i,g,km in clips: by.setdefault(ids.iloc[i],[]).append((i,g,km))
dupgroups={k:v for k,v in by.items() if len(v)>1}
identical_groups=sum(1 for k,v in dupgroups.items() if all(v[0][1].equals_exact(z[1],1e-6) for z in v[1:]))
identical_extra_rows=sum(len(v)-1 for v in dupgroups.values() if all(v[0][1].equals_exact(z[1],1e-6) for z in v[1:]))
identical_extra_km=sum(sum(z[2] for z in v[1:]) for v in dupgroups.values() if all(v[0][1].equals_exact(z[1],1e-6) for z in v[1:]))
# deterministic sample: min positive, median, max projected clipped length. Geodesic comparisons
sel=[min(clips,key=lambda x:x[2]), sorted(clips,key=lambda x:x[2])[len(clips)//2], max(clips,key=lambda x:x[2])]
geod=CRS.from_epsg(4326).get_geod(); out=[]
for i,g,km in sel:
 gg=gpd.GeoSeries([g],crs=crs).to_crs(4326).iloc[0]
 geokm=sum(abs(geod.geometry_length(p)) for p in ps(gg))/1000
 out.append({'LINEARID':ids.iloc[i],'planar_km':km,'geodesic_km':geokm,'difference_m':(geokm-km)*1000})
print({'county_clipped_records':len(clips),'repeated_id_groups':len(dupgroups),'repeated_id_extra_rows':sum(len(v)-1 for v in dupgroups.values()),'identical_geometry_duplicate_groups':identical_groups,'identical_extra_rows':identical_extra_rows,'same-id-identical-extra_km':identical_extra_km,'samples':out})