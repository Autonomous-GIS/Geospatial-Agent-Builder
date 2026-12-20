import os,pathlib,json,pandas as pd,geopandas as gpd,numpy as np
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); out=pd.read_csv(w/'hospital_road_context.csv')
# Summaries for interpretation and QA
for scale in ['1km','5km']:
 print(scale, 'median road km',out[f'{scale}_road_km'].median(),'mean',out[f'{scale}_road_km'].mean(),'median density',out[f'{scale}_road_km_per_km2'].median(),'zero count',(out[f'{scale}_road_km']==0).sum())
a=out['1km_road_km_per_km2']; b=out['5km_road_km_per_km2']
print('density directional: 5km lower',int((b<a).sum()),'higher',int((b>a).sum()),'same',int((b==a).sum()),'median change',float((b-a).median()),'median ratio',float(out.density_ratio_5km_to_1km.median()),'pearson',float(a.corr(b)))
print('CSV rows',len(out),'id duplicate',out.hospital_id.duplicated().sum(),'nulls',out.isna().sum().to_dict())
print('top/bottom density 1km')
print(out.sort_values('1km_road_km_per_km2')[['hospital_id','type','1km_road_km_per_km2','5km_road_km_per_km2']].iloc[[0,-1]].to_string(index=False))
print('top/bottom density 5km')
print(out.sort_values('5km_road_km_per_km2')[['hospital_id','type','5km_road_km_per_km2','1km_road_km_per_km2']].iloc[[0,-1]].to_string(index=False))
