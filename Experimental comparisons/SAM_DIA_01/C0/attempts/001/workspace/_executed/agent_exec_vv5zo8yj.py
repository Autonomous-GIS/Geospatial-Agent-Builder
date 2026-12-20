import geopandas as gpd,os,numpy as np,shapely
b=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(os.path.join(b,'tracts_pa.gpkg'),where="STATEFP='42' AND COUNTYFP='027'").to_crs(26918).sort_values('GEOID').reset_index(drop=True);r=gpd.read_file(os.path.join(b,'roads_pa.gpkg'),where="county_geoid='42027'").to_crs(26918).reset_index(drop=True)
p=gpd.sjoin(r[['geometry']],t[['GEOID','geometry']],predicate='intersects')
for ix,row in p[p.index==12].iterrows():
 print('pair',ix,row.GEOID,row.index_right,'r len',r.geometry.iloc[ix].length,'int',r.geometry.iloc[ix].intersection(t.geometry.iloc[row.index_right]).length)
