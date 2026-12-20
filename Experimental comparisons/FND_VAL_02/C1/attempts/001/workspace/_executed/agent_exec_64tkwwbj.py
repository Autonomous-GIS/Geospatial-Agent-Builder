import geopandas as gpd, pandas as pd, numpy as np, os
base=os.environ['AGENT_DATA_DIR']; roads=gpd.read_file(os.path.join(base,'roads_wa.gpkg'),layer='roads'); counties=gpd.read_file(os.path.join(base,'counties.geojson'))
wa=counties[counties.STATEFP=='53'].copy()
print('county geom valid',wa.geometry.is_valid.sum(),len(wa),'unique geoids',wa.GEOID.nunique())
# assign durable positional key
roads=roads.reset_index(drop=True); roads['_audit_row']=np.arange(len(roads))
# only expected state matching WA counties; evaluate all inventory
proj='EPSG:5070'
rp=roads.to_crs(proj); cp=wa[['GEOID','NAME','geometry']].to_crs(proj)
# candidate spatial join
cand=gpd.sjoin(rp[['_audit_row','geometry']],cp,how='inner',predicate='intersects')
print('candidate pairs',len(cand))
# Calculate linear overlap length for each candidate pair, zero-length boundary touches discarded
right_geom=cp.geometry.iloc[cand['index_right'].to_numpy()].reset_index(drop=True)
left_geom=rp.geometry.iloc[cand.index.to_numpy()].reset_index(drop=True)
ints=left_geom.intersection(right_geom)
cand['overlap_m']=ints.length.to_numpy()
print('positive pairs',int((cand.overlap_m>0.001).sum()),'zero',int((cand.overlap_m<=0.001).sum()))
print(cand[['GEOID','overlap_m']].head())