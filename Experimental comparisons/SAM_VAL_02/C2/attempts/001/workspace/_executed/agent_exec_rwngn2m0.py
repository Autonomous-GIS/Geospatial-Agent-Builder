import os,pathlib,pandas as pd,numpy as np, geopandas as gpd
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); r=pd.read_csv(ws/'tract_distance_sensitivity.csv'); src=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for m in ['interior','census_internal','mic_pole']:
 d=r[f'{m}_delta_km_vs_centroid']; print(m,'mean abs',round(d.abs().mean(),3),'mean signed',round(d.mean(),3),'p95 abs',round(d.abs().quantile(.95),3),'max abs tract',r.loc[d.abs().idxmax(),['GEOID','tract_name']].to_dict(),'distance pair',round(r.loc[d.abs().idxmax(),'centroid_distance_km'],3),round(r.loc[d.abs().idxmax(),f'{m}_distance_km'],3),'signed',round(d.iloc[d.abs().idxmax()],3))
print('\nTop range')
cols=['GEOID','tract_name','centroid_distance_km','interior_distance_km','census_internal_distance_km','mic_pole_distance_km','max_minus_min_distance_km','centroid_hospital_id','interior_hospital_id','census_internal_hospital_id','mic_pole_hospital_id']
print(r.nlargest(8,'max_minus_min_distance_km')[cols].to_string(index=False))
# number of unique facilities across methods per tract
ids=r[[f'{m}_hospital_id' for m in ['centroid','interior','census_internal','mic_pole']]]
print('all four same',int(ids.nunique(axis=1).eq(1).sum()),'at least 2',int(ids.nunique(axis=1).gt(1).sum()),'max distinct',int(ids.nunique(axis=1).max()))
# mean distance by each, pairwise nearest hospital ID changed against centroid already.
# centroid exception nearest identity?
print('centroid outlier row distance/methods:',r.loc[r.GEOID=='04013816502',cols].to_dict('records'))
# Within-tract candidate location planar separations in m, reconstruct projected coordinates
coords={}
for m in ['centroid','interior','census_internal','mic_pole']:
 points=gpd.GeoSeries(gpd.points_from_xy(r[f'{m}_lon'],r[f'{m}_lat']),crs=4326).to_crs(26912)
 coords[m]=np.c_[points.x,points.y]
maxsep=np.zeros(len(r)); pairlist=[]
for i,m in enumerate(coords):
 for n in list(coords)[i+1:]:
  d=np.linalg.norm(coords[m]-coords[n],axis=1); maxsep=np.maximum(maxsep,d)
print('point spread m median/p90/max',np.quantile(maxsep,[.5,.9,1]).round(1),'tract',r.loc[maxsep.argmax(),'GEOID'])
