import geopandas as gpd,os,numpy as np,shapely,pandas as pd
b=os.environ['AGENT_DATA_DIR'];t=gpd.read_file(os.path.join(b,'tracts_pa.gpkg'),where="STATEFP='42' AND COUNTYFP='027'").to_crs(26918).sort_values('GEOID').reset_index(drop=True); r=gpd.read_file(os.path.join(b,'roads_pa.gpkg'),where="county_geoid='42027'").to_crs(26918).reset_index(drop=True);r['src_id']=np.arange(len(r))
p=gpd.sjoin(r[['src_id','geometry']],t[['GEOID','geometry']],predicate='intersects')
for id in [12,31,32,45,4963]:
 print(id,'row length',r.geometry.iloc[id].length,'number pair',sum(p.src_id==id),'pairs',p[p.src_id==id][['GEOID','index_right']].values.tolist())
