import pandas as pd, os, geopandas as gpd, numpy as np
p=os.path.join(os.environ['AGENT_WORKSPACE'],'tract_distance_sensitivity.csv'); d=pd.read_csv(p)
methods=['centroid','point_on_surface','census_internal_point']
for a,b in [('point_on_surface','centroid'),('census_internal_point','centroid'),('point_on_surface','census_internal_point')]:
 x=d[a+'_distance_km']-d[b+'_distance_km']; ax=x.abs()
 print(a,'vs',b,'signed mean/median',x.mean(),x.median(),'abs mean med p90 p95 max',ax.mean(),ax.median(),ax.quantile(.9),ax.quantile(.95),ax.max(),'within .1/.5/1 km',[(ax<=v).mean() for v in [.1,.5,1]])
print('any switch', (d[[m+'_hospital_id' for m in methods]].nunique(axis=1)>1).sum())
print('all exact same count', (d[[m+'_hospital_id' for m in methods]].nunique(axis=1)==1).sum())
print('centroid vs points distances switches comparison')
for m in methods[1:]: print(m,int((d[m+'_hospital_id']!=d.centroid_hospital_id).sum()))
print('top spread')
cols=['GEOID','NAME'] + [m+'_distance_km' for m in methods]+['max_minus_min_km']+[m+'_hospital_id' for m in methods]
print(d.nlargest(10,'max_minus_min_km')[cols].to_string(index=False))
print('top abs centroid shift point surface')
d['abs_ps']=abs(d.point_on_surface_distance_km-d.centroid_distance_km)
d['abs_census']=abs(d.census_internal_point_distance_km-d.centroid_distance_km)
print(d.nlargest(6,'max_minus_min_km')[['GEOID','NAME','abs_ps','abs_census','point_on_surface_minus_centroid_km','census_internal_minus_centroid_km']].to_string(index=False))
print('missing',d.isna().sum().sum(),'duplicates',d.GEOID.duplicated().sum())