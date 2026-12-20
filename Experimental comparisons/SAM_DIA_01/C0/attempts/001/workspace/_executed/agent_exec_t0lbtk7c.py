import pandas as pd,os,numpy as np
p=os.path.join(os.environ['AGENT_WORKSPACE'],'tract_road_method_comparison.csv');d=pd.read_csv(p)
print('clipped min/max',d.clipped_length_km.min(),d.clipped_length_km.max())
for method in ['midpoint','largest_overlap']:
 c=d[f'{method}_minus_clipped_km']; q=d[f'{method}_change_pct']
 print(method,'delta km min/max',c.min(),c.max(),'max abs km',c.abs().max(),'max abs pct',q.abs().max(),'median abs pct',q.abs().median(),'tracts >5%',int((q.abs()>5).sum()),'>10',int((q.abs()>10).sum()),'increased',int((c>0).sum()),'decreased',int((c<0).sum()))
 print('most pos',d.loc[c.idxmax(),['GEOID','clipped_length_km',f'{method}_assigned_length_km',f'{method}_minus_clipped_km',f'{method}_change_pct']].to_dict())
 print('most neg',d.loc[c.idxmin(),['GEOID','clipped_length_km',f'{method}_assigned_length_km',f'{method}_minus_clipped_km',f'{method}_change_pct']].to_dict())
print('total feature assignments', d[['clipped_feature_count','midpoint_feature_count','largest_overlap_feature_count']].sum().to_dict())
print('csv size',os.path.getsize(p))