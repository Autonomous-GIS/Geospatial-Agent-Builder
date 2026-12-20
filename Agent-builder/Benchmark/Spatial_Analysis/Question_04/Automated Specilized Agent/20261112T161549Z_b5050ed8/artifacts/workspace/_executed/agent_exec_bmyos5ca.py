import os, geopandas as gpd, numpy as np
base=os.environ['AGENT_DATA_DIR']; n=gpd.read_file(os.path.join(base,'nta_brooklyn.gpkg')); a=gpd.read_file(os.path.join(base,'school_summary_a.gpkg')); b=gpd.read_file(os.path.join(base,'school_summary_b.gpkg'))
for label,x in [('A',a),('B',b)]:
 rows=[]
 for _,r in n.iterrows():
  gg=x.loc[x.nta2020==r.nta2020].geometry.iloc[0]
  rows.append((r.geometry.equals(gg),r.geometry.equals_exact(gg,1e-9),r.geometry.hausdorff_distance(gg),r.geometry.symmetric_difference(gg).area))
 print(label,'topo_equal',sum(z[0] for z in rows),'equals_exact tol 1e-9',sum(z[1] for z in rows),'max hausdorff',max(z[2] for z in rows),'max symdiff deg2',max(z[3] for z in rows))
