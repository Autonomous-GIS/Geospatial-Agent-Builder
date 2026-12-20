import geopandas as gpd, os
w=os.environ['AGENT_WORKSPACE']; t=gpd.read_file(w+'/maricopa_roads_by_tract.gpkg',layer='tracts',engine='pyogrio')
idx=t.sindex; overlaps=[]; boundarypairs=0
for i,geom in enumerate(t.geometry):
 for j in idx.query(geom):
  if j>i:
   inter=geom.intersection(t.geometry.iloc[j])
   if inter.area>1e-6: overlaps.append((i,int(j),inter.area))
   elif not inter.is_empty: boundarypairs+=1
print('intersect tract pairs',boundarypairs+len(overlaps),'positive area overlaps',len(overlaps),'max',max([x[2] for x in overlaps],default=0))
