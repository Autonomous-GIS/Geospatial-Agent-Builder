import geopandas as gpd,os
b=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(os.path.join(b,'tracts_pa.gpkg'),where="COUNTYFP='027' AND STATEFP='42'").to_crs(26918)
bbox=tuple(gpd.read_file(os.path.join(b,'tracts_pa.gpkg'),where="COUNTYFP='027' AND STATEFP='42'").total_bounds)
rbox=gpd.read_file(os.path.join(b,'roads_pa.gpkg'),bbox=bbox).to_crs(26918)
u=t.geometry.union_all(); other=rbox[rbox.county_geoid!='42027']
ints=other.geometry.intersection(u)
print(len(other), 'noncounty intersection length km',ints.length.sum()/1000, 'nonzero',sum(ints.length>0), 'all feats',len(rbox))
