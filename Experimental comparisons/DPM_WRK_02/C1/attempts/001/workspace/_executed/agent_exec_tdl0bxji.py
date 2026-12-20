import geopandas as gpd,os,pandas as pd,shapely
base=os.environ['AGENT_DATA_DIR'];tr=gpd.read_file(os.path.join(base,'tracts_az.gpkg'),layer='tracts');tr=tr[tr.GEOID.str.startswith('04013')].reset_index(drop=True).to_crs(26912)
r=gpd.read_file(os.path.join(base,'roads_az.gpkg'),layer='roads');r=r[r.county_geoid.eq('04013')].copy();r['source_row_id']=r.index+1;r=r.to_crs(26912)
p=gpd.sjoin(r[['source_row_id','geometry']],tr[['GEOID','geometry']],how='inner',predicate='intersects')
print(p.groupby('source_row_id').size().describe(percentiles=[.5,.9,.99,.999]).to_dict())
print('multi groups',int((p.groupby('source_row_id').size()>1).sum()),'max',int(p.groupby('source_row_id').size().max()))