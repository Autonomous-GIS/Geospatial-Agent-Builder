import geopandas as gpd,os
b=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(os.path.join(b,'tracts_pa.gpkg'),where="COUNTYFP='027' AND STATEFP='42'")
bbox=tuple(t.total_bounds)
rbox=gpd.read_file(os.path.join(b,'roads_pa.gpkg'),bbox=bbox,columns=['county_geoid','geometry'])
print('bbox roads',len(rbox),'county vals',rbox.county_geoid.value_counts(dropna=False).head(8).to_dict())
# candidate roads not tagged county 42027 that intersect tract polygons
other=rbox[rbox.county_geoid!='42027'].to_crs(t.crs)
t=t.to_crs(t.crs)
print('other count',len(other),'other intersects tract',other.intersects(t.geometry.union_all()).sum(),'length intersects km',other.geometry.intersection(t.geometry.union_all()).length.sum()/1000)
