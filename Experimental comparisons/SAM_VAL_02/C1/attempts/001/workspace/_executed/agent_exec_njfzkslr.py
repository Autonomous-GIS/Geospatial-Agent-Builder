# Re-load analytical tables independently for summary and write interpretation.
import os, geopandas as gpd, pandas as pd, numpy as np
base=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
tracts=gpd.read_file(os.path.join(base,'tracts_az.gpkg')); tr=tracts[tracts.COUNTYFP.astype(str).str.zfill(3)=='013'].reset_index(drop=True)
out=pd.read_csv(os.path.join(ws,'tract_distance_sensitivity.csv'))
methods=['centroid','point_on_surface','polylabel_50m','census_internal_point']
for m in methods:
 d=out[m+'_distance_km']
 print(m,'mean',d.mean(),'median',d.median(),'p90',d.quantile(.9),'p95',d.quantile(.95))
basev=out.centroid_distance_km
for m in methods[1:]:
 d=out[m+'_delta_vs_centroid_km']; ab=d.abs()
 print('\n',m,'inc',int((d>1e-8).sum()),'dec',int((d < -1e-8).sum()),'same',int((d.abs()<=1e-8).sum()))
 idx=ab.idxmax(); print('max tract',out.loc[idx,['GEOID','tract_name', 'centroid_distance_km',m+'_distance_km',m+'_delta_vs_centroid_km','centroid_hospital_id',m+'_hospital_id']].to_dict())
 idxs=ab.nlargest(5).index
 print('top ids',out.loc[idxs,'GEOID'].tolist(), 'diffs',ab.loc[idxs].round(3).tolist())
 print('switch examples',out.loc[out.centroid_hospital_id!=out[m+'_hospital_id'],['GEOID','centroid_distance_km',m+'_distance_km',m+'_delta_vs_centroid_km','centroid_hospital_id',m+'_hospital_id']].head(2).to_dict('records'))
print('overall centroid facility type?')
print('mean diff from external?')