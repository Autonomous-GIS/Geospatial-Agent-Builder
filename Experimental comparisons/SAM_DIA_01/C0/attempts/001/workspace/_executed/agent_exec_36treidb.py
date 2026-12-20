import geopandas as gpd,os,numpy as np,shapely,pandas as pd
b=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(os.path.join(b,'tracts_pa.gpkg'),where="STATEFP='42' AND COUNTYFP='027'").to_crs(26918).sort_values('GEOID').reset_index(drop=True)
r=gpd.read_file(os.path.join(b,'roads_pa.gpkg'),where="county_geoid='42027'").to_crs(26918).reset_index(drop=True); r['src_id']=np.arange(len(r))
p=gpd.sjoin(r[['src_id','geometry']],t[['GEOID','geometry']],how='inner',predicate='intersects')
print(p.head().to_string()); print('index sample',p.index[:10].tolist(),p['src_id'].head(10).tolist(),p['index_right'].head(10).tolist())
lg=r.geometry.to_numpy()[p.index.to_numpy()]; tg=t.geometry.to_numpy()[p.index_right.to_numpy()]
ln=shapely.length(shapely.intersection(lg,tg)); p['len']=ln
print(p.sort_values('len',ascending=False)[['src_id','GEOID','len']].head().to_string(index=False))
sm=p.groupby('src_id')['len'].sum(); exceed=sm[sm>r.length*1.001]
print('sum',sm.sum()/1000,'src length',r.length.sum()/1000,'exceed ct',len(exceed),'sample',exceed.head().to_dict())
