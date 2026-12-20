import os,pyproj
pyproj.datadir.set_data_dir(pyproj.datadir.get_data_dir())
from pyproj import Transformer
from shapely.ops import transform
import geopandas as gpd,numpy as np
D=os.environ['AGENT_DATA_DIR'];a=gpd.read_file(os.path.join(D,'watershed_boundary_a.gpkg'));b=gpd.read_file(os.path.join(D,'watershed_boundary_b.gpkg'));pt=gpd.read_file(os.path.join(D,'conestoga_outlet.gpkg')).geometry.iloc[0]
print('point WGS',pt.x,pt.y)
for label,g in [('A',a),('B',b)]:
 idx=g.geometry.apply(lambda x:x.covers(pt))
 print(label,'containing outlet',g.loc[idx,['huc8','name','areasqkm','areaacres','tohuc','states']].to_dict('records'))
print('Identity sets',set(a.huc8)==set(b.huc8),set(a.objectid)==set(b.objectid))
for c in a.columns:
 if c!='geometry':
  aa=a.set_index('huc8')[c].sort_index().fillna('NA');bb=b.set_index('huc8')[c].sort_index().fillna('NA')
  if not aa.equals(bb): print('attribute differs',c)
tr=Transformer.from_crs(4326,26918,always_xy=True).transform
A={r.huc8:transform(tr,r.geometry) for _,r in a.iterrows()}; B={r.huc8:transform(tr,r.geometry) for _,r in b.iterrows()}
rows=[]
for h in sorted(A):
 ga,gb=A[h],B[h]; sym=ga.symmetric_difference(gb).area
 if sym>0.01:rows.append((h,a.loc[a.huc8==h,'name'].iloc[0],ga.area/1e6,gb.area/1e6,sym/1e6,ga.intersection(gb).area/ga.union(gb).area))
print('geometry differs',len(rows),'of',len(A));print('largest',sorted(rows,key=lambda x:-x[4]))