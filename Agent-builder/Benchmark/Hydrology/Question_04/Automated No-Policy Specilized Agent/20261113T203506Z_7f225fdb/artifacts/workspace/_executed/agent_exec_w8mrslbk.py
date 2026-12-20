import geopandas as gpd,os, numpy as np
from shapely.geometry import Point
D=os.environ['AGENT_DATA_DIR']; a=gpd.read_file(os.path.join(D,'watershed_boundary_a.gpkg')); b=gpd.read_file(os.path.join(D,'watershed_boundary_b.gpkg')); pt=gpd.read_file(os.path.join(D,'conestoga_outlet.gpkg')).geometry.iloc[0]
print('feature identity sets',set(a.huc8)==set(b.huc8),set(a.objectid)==set(b.objectid), 'huc8 counts',a.huc8.nunique(),b.huc8.nunique())
print('attr equality counts')
for c in a.columns:
 if c!='geometry':
  neq=(a.set_index('huc8')[c].sort_index().fillna('NA') != b.set_index('huc8')[c].sort_index().fillna('NA')).sum() if c in b.columns else None
  if neq: print(c,neq)
for label,g in [('A',a),('B',b)]:
 idx=g.to_crs(4326).geometry.apply(lambda x:x.covers(pt))
 print(label,'containing outlet',g.loc[idx,['huc8','name','areasqkm','areaacres','tohuc','states']].to_dict('records'))
# project area, symmetric differences per corresponding HUC8
A=a.to_crs(26918).set_index('huc8'); B=b.to_crs(26918).set_index('huc8')
rows=[]
for h in sorted(set(A.index)&set(B.index)):
 ga,gb=A.loc[h].geometry,B.loc[h].geometry
 inter=ga.intersection(gb).area; union=ga.union(gb).area
 if ga.symmetric_difference(gb).area>0.01: rows.append((h,A.loc[h]['name'],ga.area/1e6,gb.area/1e6,ga.symmetric_difference(gb).area/1e6,inter/union))
print('geometry differs count',len(rows),'of',len(A));print('biggest discrepancies',sorted(rows,key=lambda x:-x[4])[:20])
# nearest point/polygon boundaries and target likely HUCs
