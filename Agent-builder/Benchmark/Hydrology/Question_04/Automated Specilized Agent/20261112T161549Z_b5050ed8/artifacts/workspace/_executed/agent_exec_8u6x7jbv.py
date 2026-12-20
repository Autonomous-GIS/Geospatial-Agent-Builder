import os,geopandas as gpd,pandas as pd
from shapely.ops import unary_union
base=os.environ['AGENT_DATA_DIR'];ws=os.environ['AGENT_WORKSPACE']
for f in ['watershed_boundary_a.gpkg','watershed_boundary_b.gpkg']:
 x=gpd.read_file(base+'/'+f);sub=x[x.huc12.notna()].copy();sub['huc12']=sub.huc12.astype(str);sub['tohuc']=sub.tohuc.astype(str)
 target=sub.loc[sub.objectid==20338].iloc[0]; seen={target.huc12}; todo=[target.huc12]
 while todo:
  nxt=todo.pop()
  children=set(sub.loc[sub.tohuc==nxt,'huc12'])-seen
  seen.update(children);todo.extend(children)
 units=sub[sub.huc12.isin(seen)].copy();u=units.to_crs(26918);union=unary_union(u.geometry)
 print('\n',f,'count',len(units),'ids',sorted(seen),'attr sum',units.areasqkm.sum(),'geom sum km2',u.geometry.area.sum()/1e6,'union km2',union.area/1e6,'overlap excess km2',(u.geometry.area.sum()-union.area)/1e6,'target boundary distance',units.to_crs(26918).loc[units.objectid==20338].geometry.boundary.distance(gpd.read_file(base+'/conestoga_outlet.gpkg').to_crs(26918).geometry.iloc[0]).iloc[0]/1000)
 print('topology closure code path list',units.sort_values('huc12')[['objectid','name','huc12','tohuc','areasqkm']].to_dict('records'))
 # output aggregate polygon and exact contributing constituent boundaries as multiple records
 # target unit output all polygons in a separate layer for clarity
 units.to_file(ws+('/upstream_HUC12_network_A.gpkg' if f.endswith('_a.gpkg') else '/upstream_HUC12_network_B.gpkg'),driver='GPKG')
 # union feature
 out=gpd.GeoDataFrame([{'target_station':'01576500','target_huc12':target.huc12,'n_units_incl_target':len(units),'sum_source_areasqkm':units.areasqkm.sum(),'scope':'recursive upstream HUC12 units plus entire target HUC12; not clipped at station'},],geometry=[union],crs=26918)
 out.to_file(ws+('/upstream_HUC12_union_A.gpkg' if f.endswith('_a.gpkg') else '/upstream_HUC12_union_B.gpkg'),driver='GPKG')
