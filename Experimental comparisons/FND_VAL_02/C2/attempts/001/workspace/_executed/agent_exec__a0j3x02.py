import os,geopandas as gpd,shapely
root=os.environ['AGENT_DATA_DIR']; r=gpd.read_file(os.path.join(root,'roads_wa.gpkg'),layer='roads',columns=['LINEARID','FULLNAME','county_geoid']); c=gpd.read_file(os.path.join(root,'counties.geojson'),where="GEOID = '53033'")
for linearid in ['110854140680','110854230382','1106092828292']:
 row=r[r.LINEARID==linearid].iloc[0]; pt=row.geometry.interpolate(.5,normalized=True)
 print(linearid,row.FULLNAME,'bounds',row.geometry.bounds,'mid',pt.x,pt.y,'county contains',c.geometry.iloc[0].covers(pt),'intersection deg',row.geometry.intersection(c.geometry.iloc[0]).length,'diff',row.geometry.difference(c.geometry.iloc[0]).length)
print('King bounds',c.total_bounds)
