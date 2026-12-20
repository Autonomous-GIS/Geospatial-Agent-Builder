import os,geopandas as gpd,shapely
root=os.environ['AGENT_DATA_DIR']; r=gpd.read_file(os.path.join(root,'roads_wa.gpkg'),layer='roads',columns=['LINEARID','FULLNAME','county_geoid']); c=gpd.read_file(os.path.join(root,'counties.geojson'),where="STATEFP = '53'")
for lid in ['110854140680','110854230382','1106092828292']:
 row=r[r.LINEARID==lid].iloc[0]; pt=row.geometry.interpolate(.5,normalized=True)
 hits=[]
 for j,geom in enumerate(c.geometry):
  d=pt.distance(geom)
  if d<.01 or geom.covers(pt): hits.append((c.iloc[j].GEOID,c.iloc[j].NAME,geom.covers(pt),d))
 print(lid, pt.wkt,'nearest',sorted([(pt.distance(g),c.iloc[i].GEOID,c.iloc[i].NAME) for i,g in enumerate(c.geometry)])[:3], 'parts',len(c.loc[c.GEOID=='53033'].geometry.iloc[0].geoms))
king=c.loc[c.GEOID=='53033'].geometry.iloc[0]
print('King polygons',len(king.geoms),'holes',sum(len(p.interiors) for p in king.geoms),'area',king.area)
