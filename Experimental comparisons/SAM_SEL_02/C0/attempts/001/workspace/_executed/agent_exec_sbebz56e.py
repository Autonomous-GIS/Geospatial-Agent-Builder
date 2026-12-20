import geopandas as gpd, os
base=os.environ['AGENT_DATA_DIR']
t4326=gpd.read_file(os.path.join(base,'tracts_pa.gpkg'),layer='tracts',where="COUNTYFP = '027'")
bbox=tuple(t4326.total_bounds)
near=gpd.read_file(os.path.join(base,'roads_pa.gpkg'),layer='roads',bbox=bbox)
print('bbox features',len(near),'county codes',near.county_geoid.value_counts().head(10).to_dict())
# actual lines intersecting tract coverage by non-42027 codes, count and projected clipped length
near=near.to_crs('EPSG:26918'); tt=t4326.to_crs('EPSG:26918')
poly=tt.geometry.unary_union
other=near[near.county_geoid!='42027']
inter=other.geometry.intersection(poly)
print('other intersect count',int((~inter.is_empty).sum()),'length km',inter.length.sum()/1000)
