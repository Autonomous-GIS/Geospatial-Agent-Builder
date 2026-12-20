import os,geopandas as gpd
from shapely.ops import unary_union
base=os.environ['AGENT_DATA_DIR']; geoms=[]; layers=[]
for fn in ['watershed_boundary_a.gpkg','watershed_boundary_b.gpkg']:
 x=gpd.read_file(base+'/'+fn);sub=x[x.huc12.notna()].copy();sub['huc12']=sub.huc12.astype(str);sub['tohuc']=sub.tohuc.astype(str);t=sub.loc[sub.objectid==20338].iloc[0]; seen={t.huc12};todo=[t.huc12]
 while todo:
  curr=todo.pop();child=set(sub.loc[sub.tohuc==curr,'huc12'])-seen;seen|=child;todo+=list(child)
 group=sub[sub.huc12.isin(seen)].to_crs(26918);u=unary_union(group.geometry);geoms.append(u)
 # pairwise overlap sum based on union (excess)
 print(fn,'13 units sum area',group.geometry.area.sum()/1e6,'union',u.area/1e6,'overlap excess',(group.geometry.area.sum()-u.area)/1e6,'extent coverage within containing HUC8?')
# differences unions
A,B=geoms; print('13-HUC aggregates A/B: area A/B',A.area/1e6,B.area/1e6,'A-B symdiff km2',A.symmetric_difference(B).area/1e6,'IoU',A.intersection(B).area/A.union(B).area,'Hausdorff boundary',A.boundary.hausdorff_distance(B.boundary))
# Check all small units
for fn in ['watershed_boundary_a.gpkg','watershed_boundary_b.gpkg']:
 x=gpd.read_file(base+'/'+fn);g=x[x.source_layer==6].to_crs(26918);u=unary_union(g.geometry)
 print(fn,'all47 sum',g.geometry.area.sum()/1e6,'union',u.area/1e6,'excess', (g.geometry.area.sum()-u.area)/1e6)
