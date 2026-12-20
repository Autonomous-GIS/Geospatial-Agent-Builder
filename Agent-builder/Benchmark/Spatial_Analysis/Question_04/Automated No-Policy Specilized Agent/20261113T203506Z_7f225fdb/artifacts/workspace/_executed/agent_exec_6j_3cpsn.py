import geopandas as gpd, os, shapely
D=os.environ['AGENT_DATA_DIR']; a=gpd.read_file(os.path.join(D,'school_summary_a.gpkg')); b=gpd.read_file(os.path.join(D,'school_summary_b.gpkg')); n=gpd.read_file(os.path.join(D,'nta_brooklyn.gpkg'))
for k in ['BK0101','BK0102']:
 for nm,g in [('a',a),('b',b),('n',n)]:
  r=g[g.nta2020==k].iloc[0]
  print(k,nm,r.geometry.geom_type,r.geometry.bounds,'area',r.geometry.area,'valid',r.geometry.is_valid,'wkb start',r.geometry.wkb[:14].hex())
 print('a equals n?',a[a.nta2020==k].geometry.iloc[0].equals(n[n.nta2020==k].geometry.iloc[0]))
print('keys same',set(a.nta2020)==set(n.nta2020))
# inspect diff summary metrics
print('A null counts',a.school_count.isna().sum(),'geometry types',a.geom_type.value_counts().to_dict())
