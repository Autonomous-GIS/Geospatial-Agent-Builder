import os,pyproj,geopandas as gpd
from pyproj import Transformer
from shapely.ops import transform
D=os.environ['AGENT_DATA_DIR'];a=gpd.read_file(os.path.join(D,'watershed_boundary_a.gpkg'));b=gpd.read_file(os.path.join(D,'watershed_boundary_b.gpkg'));pt=gpd.read_file(os.path.join(D,'conestoga_outlet.gpkg')).geometry.iloc[0]
for label,g in [('A',a),('B',b)]:
 z=g[g.geometry.apply(lambda x:x.covers(pt))]
 print(label,z[['objectid','huc12','name','areasqkm','areaacres','tohuc','loaddate']].to_string(index=False))
print('fields',len(a),len(b),'all nongeom attrs identical:', all(a.set_index('objectid')[c].sort_index().equals(b.set_index('objectid')[c].sort_index()) for c in a.columns if c not in ['objectid','geometry']))
tr=Transformer.from_crs(4326,26918,always_xy=True).transform
A={r.objectid:transform(tr,r.geometry) for _,r in a.iterrows()}; B={r.objectid:transform(tr,r.geometry) for _,r in b.iterrows()}
rows=[]
for i in A:
 ga,gb=A[i],B[i]; sym=ga.symmetric_difference(gb).area
 if sym>0.01:
  rows.append((i,a.loc[a.objectid==i,'huc12'].iloc[0],a.loc[a.objectid==i,'name'].iloc[0],ga.area/1e6,gb.area/1e6,sym/1e6,ga.intersection(gb).area/ga.union(gb).area))
print('geom differences',len(rows),'/',len(A));print('largest',sorted(rows,key=lambda r:-r[5])[:10])