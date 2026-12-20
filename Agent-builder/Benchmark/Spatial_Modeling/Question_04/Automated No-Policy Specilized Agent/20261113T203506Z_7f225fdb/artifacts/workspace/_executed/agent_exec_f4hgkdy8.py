import os, geopandas as gpd, numpy as np, pandas as pd
D=os.environ['AGENT_DATA_DIR']; a=gpd.read_file(os.path.join(D,'pm25_candidate_a.gpkg')); b=gpd.read_file(os.path.join(D,'pm25_candidate_b.gpkg')); m=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg'))
x=a[['location_id','predicted_ug_m3']].merge(b[['location_id','predicted_ug_m3']],on='location_id',suffixes=('_a','_b'))
x['delta']=x.predicted_ug_m3_b-x.predicted_ug_m3_a
xy=np.array([(g.x,g.y) for g in a.geometry]); x['lon']=xy[:,0];x['lat']=xy[:,1]
print('differing bbox',x[x.delta!=0][['lon','lat']].agg(['min','max']).to_string())
print('difference by lat/lon quantile');print(x.groupby(pd.cut(x.lon,5),observed=False).delta.agg(['count','sum','mean']).to_string())
print('diff coords')
print(x[x.delta!=0].sort_values('lon')[['location_id','lon','lat','delta']].to_string(index=False))