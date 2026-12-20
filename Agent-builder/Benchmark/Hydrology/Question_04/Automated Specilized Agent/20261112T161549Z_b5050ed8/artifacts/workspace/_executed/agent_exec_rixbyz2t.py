import os,geopandas as gpd, collections
for fname in ['watershed_boundary_a.gpkg','watershed_boundary_b.gpkg']:
 x=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/'+fname)
 sub=x[x.huc12.notna()].copy();sub['huc12']=sub.huc12.astype(str);sub['tohuc']=sub.tohuc.astype(str)
 r=sub[sub.objectid==20338].iloc[0]; print('\n',fname,'target huc',r.huc12,'tohuc',r.tohuc,'name',r['name'])
 # traverse upstream, find units that flow to current ID repeatedly
 seen=set(); frontier={r.huc12}; layers=[]
 while frontier:
  f=frontier.pop()
  if f in seen: continue
  seen.add(f)
  children=set(sub.loc[sub.tohuc==f,'huc12'])-seen
  if children: layers.append((f,children)); frontier.update(children)
 up=sub[sub.huc12.isin(seen)]
 print('unit count including target',len(up),'ID set',sorted(up.huc12))
 print(up[['objectid','name','huc12','tohuc','areasqkm']].sort_values('huc12').to_string(index=False))
 print('sum reported area',up.areasqkm.sum(),'upstream only area',up.loc[up.huc12!=r.huc12,'areasqkm'].sum())
