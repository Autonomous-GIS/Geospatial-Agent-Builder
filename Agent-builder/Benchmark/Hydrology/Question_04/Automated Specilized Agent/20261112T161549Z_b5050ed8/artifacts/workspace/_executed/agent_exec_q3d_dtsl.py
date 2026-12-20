import os,geopandas as gpd,pandas as pd,numpy as np,datetime
from shapely.ops import unary_union
base=os.environ['AGENT_DATA_DIR'];a=gpd.read_file(base+'/watershed_boundary_a.gpkg');b=gpd.read_file(base+'/watershed_boundary_b.gpkg')
A=a.set_index('objectid').sort_index();B=b.set_index('objectid').sort_index(); cols=[c for c in a.columns if c not in ['geometry','objectid']]
# normalize null equality
mismatch=[]
for c in cols:
 eq=(A[c].fillna('__NULL__').astype(str)==B[c].fillna('__NULL__').astype(str))
 if not eq.all():mismatch.append((c,int((~eq).sum())))
print('features IDs same',set(A.index)==set(B.index),'attribute mismatch fields/count',mismatch)
print('loaddate timestamps',[(v,datetime.datetime.fromtimestamp(v/1000,datetime.timezone.utc).isoformat()) for v in sorted(a.loaddate.unique())])
# relevant geometry A/B in UTM
for oid in [297,20338]:
 ra=A.loc[oid];rb=B.loc[oid]
 ga=gpd.GeoSeries([ra.geometry],crs=a.crs).to_crs(26918).iloc[0];gb=gpd.GeoSeries([rb.geometry],crs=b.crs).to_crs(26918).iloc[0]
 print('TARGET',oid,ra['name'],'areaA',ga.area/1e6,'areaB',gb.area/1e6,'delta%',(gb.area-ga.area)/ga.area*100,'symdiff km2',ga.symmetric_difference(gb).area/1e6,'IoU',ga.intersection(gb).area/ga.union(gb).area,'Hausdorff',ga.boundary.hausdorff_distance(gb.boundary),'attr_sqkm',ra.areasqkm,rb.areasqkm)
# projection valid for region all record metrics
d=[]
for oid in A.index:
 ga=gpd.GeoSeries([A.loc[oid].geometry],crs=a.crs).to_crs(26918).iloc[0];gb=gpd.GeoSeries([B.loc[oid].geometry],crs=b.crs).to_crs(26918).iloc[0]
 d.append((oid,A.loc[oid]['name'],A.loc[oid]['source_layer'],ga.symmetric_difference(gb).area/1e6,ga.intersection(gb).area/ga.union(gb).area,ga.boundary.hausdorff_distance(gb)))
df=pd.DataFrame(d,columns=['objectid','name','source_layer','symmetric_difference_km2','IoU','hausdorff_boundary_m'])
print('summary 51 features symdiff sum/median/range',df.symmetric_difference_km2.sum(),df.symmetric_difference_km2.median(),df.symmetric_difference_km2.min(),df.symmetric_difference_km2.max())
print('IoU mean median range',df.IoU.mean(),df.IoU.median(),df.IoU.min(),df.IoU.max())
print('Hausdorff max',df.hausdorff_boundary_m.max(),'median',df.hausdorff_boundary_m.median())
# containment distances point to each one
p=gpd.read_file(base+'/conestoga_outlet.gpkg').to_crs(26918).geometry.iloc[0]
for tag,x in [('A',a),('B',b)]:
 z=x.to_crs(26918);print(tag,'cover ids',z[z.geometry.covers(p)][['objectid','name','huc8','source_layer','areasqkm']].to_dict('records'))
 for oid in [297,20338]:
  r=z[z.objectid==oid].iloc[0]; print(tag,'outlet inside',oid,r.geometry.covers(p),'distance boundary km',r.geometry.boundary.distance(p)/1000,'area km2',r.geometry.area/1e6)
