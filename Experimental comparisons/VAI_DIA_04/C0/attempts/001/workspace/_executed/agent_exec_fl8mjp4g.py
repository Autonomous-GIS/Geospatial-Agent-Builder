import geopandas as gpd,os,sqlite3
root=os.environ['AGENT_DATA_DIR']; p=os.path.join(root,'roads_pa.gpkg'); c=gpd.read_file(os.path.join(root,'counties.geojson')); ct=c[c.GEOID=='42027']; b=tuple(ct.total_bounds); print(b)
near=gpd.read_file(p,bbox=b)
print(len(near),near.county_geoid.value_counts().head(20).to_dict())
project=near.to_crs(26918); poly=ct.to_crs(26918).geometry.iloc[0]
sel=project.geometry.intersects(poly)
cl=project.loc[sel].geometry.intersection(poly)
print('bbox feature len',project.length.sum()/1000,'intersecting rows',sum(sel),'clip length',cl.length.sum()/1000)
print('intersecting by county',near.loc[sel,'county_geoid'].value_counts().head(20).to_dict())
print('all rows by county distinct',near.county_geoid.value_counts().head())