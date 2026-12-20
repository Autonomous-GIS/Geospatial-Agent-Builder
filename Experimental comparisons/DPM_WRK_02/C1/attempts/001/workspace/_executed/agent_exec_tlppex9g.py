import geopandas as gpd, os, pandas as pd, time
base=os.environ['AGENT_DATA_DIR']; tr=gpd.read_file(os.path.join(base,'tracts_az.gpkg'),layer='tracts'); tr=tr[tr.GEOID.str.startswith('04013')].copy()
ro=gpd.read_file(os.path.join(base,'roads_az.gpkg'),layer='roads'); ro=ro[ro.county_geoid=='04013'].copy()
print(len(ro),len(tr))
# projected spatial join candidate estimate
tr=tr.to_crs(26912); ro=ro.to_crs(26912)
print('bounds',tr.total_bounds,ro.total_bounds)
t0=time.time(); pairs=gpd.sjoin(ro[['LINEARID','geometry']],tr[['GEOID','geometry']],how='inner',predicate='intersects'); print('pairs',len(pairs),'time',time.time()-t0,'matches roads',pairs.index.nunique())