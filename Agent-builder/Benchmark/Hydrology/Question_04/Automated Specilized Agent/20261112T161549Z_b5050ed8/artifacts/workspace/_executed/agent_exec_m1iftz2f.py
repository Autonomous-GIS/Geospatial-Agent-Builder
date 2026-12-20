import os,geopandas as gpd,numpy as np,pandas as pd,json
from shapely.ops import unary_union
base=os.environ['AGENT_DATA_DIR']; a=gpd.read_file(base+'/watershed_boundary_a.gpkg'); b=gpd.read_file(base+'/watershed_boundary_b.gpkg')
A=a.set_index('objectid');B=b.set_index('objectid'); rows=[]
for i in A.index:
 ga=gpd.GeoSeries([A.loc[i].geometry],crs=a.crs).to_crs(26918).iloc[0]
 gb=gpd.GeoSeries([B.loc[i].geometry],crs=b.crs).to_crs(26918).iloc[0]
 intarea=ga.intersection(gb).area; un=ga.union(gb).area; sym=ga.symmetric_difference(gb).area
 rows.append({'objectid':i,'name':A.loc[i,'name'],'huc8':A.loc[i,'huc8'],'source_layer':A.loc[i,'source_layer'],'area_A_km2':ga.area/1e6,'area_B_km2':gb.area/1e6,'delta_B_minus_A_km2':(gb.area-ga.area)/1e6,'symdiff_km2':sym/1e6,'IoU':intarea/un,'max_boundary_diff_m':ga.boundary.hausdorff_distance(gb.boundary)})
df=pd.DataFrame(rows)
print('all features count',len(df),'different',sum(~A.geometry.equals(B.geometry)))
print('symdiff sum (features; hierarchical overlaps count more than once)',df.symdiff_km2.sum(),'median',df.symdiff_km2.median(),'p90',df.symdiff_km2.quantile(.9),'max',df.nlargest(5,'symdiff_km2')[['objectid','name','source_layer','symdiff_km2','IoU','max_boundary_diff_m']].to_dict('records'))
print('area delta extrema',df.loc[df.delta_B_minus_A_km2.abs().nlargest(5).index,['objectid','name','area_A_km2','area_B_km2','delta_B_minus_A_km2','symdiff_km2','IoU']].to_dict('records'))
print('IoU range/median',df.IoU.min(),df.IoU.median(),df.IoU.quantile(.1))
print('boundary Hausdorff m max/median',df.max_boundary_diff_m.max(),df.max_boundary_diff_m.median())
# identify meaningful rows and exact field mismatches (nongeometry)
cols=[c for c in a.columns if c!='geometry']
merged=A[cols].compare(B[cols])
print('attr mismatches',len(merged))
for oid in [297,20338,57390,20278,20316,19792,19795]:print(df[df.objectid==oid].to_dict('records')[0])
# layer 6 spatial partition overlap and broader inclusion within layer 4
for nm,x in [('A',a),('B',b)]:
 xx=x[x.source_layer==6].to_crs(26918); hh=x[x.source_layer==4].to_crs(26918)
 u6=unary_union(xx.geometry); u4=unary_union(hh.geometry)
 pair_sum=xx.geometry.area.sum(); print(nm,'layer6 area sum, union, overlap excess km2',pair_sum/1e6,u6.area/1e6,(pair_sum-u6.area)/1e6,'layer6 outside layer4 union km2',u6.difference(u4).area/1e6)
# save csv
ws=os.environ['AGENT_WORKSPACE'];df.to_csv(ws+'/boundary_product_comparison.csv',index=False)
print('wrote',ws+'/boundary_product_comparison.csv')