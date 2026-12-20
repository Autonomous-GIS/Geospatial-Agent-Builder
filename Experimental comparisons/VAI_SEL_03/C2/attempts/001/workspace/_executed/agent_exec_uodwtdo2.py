import os,pandas as pd,numpy as np
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(w/'tract_location_check.csv')
delta=d.distance_difference_rep_minus_centroid_km
print('mean delta',delta.mean(),'median abs',delta.abs().median(),'p90abs',delta.abs().quantile(.9),'p95abs',delta.abs().quantile(.95),'maxabs',delta.abs().max())
print('rep farther',sum(delta>1e-9),'rep closer',sum(delta< -1e-9),'same',sum(np.isclose(delta,0,atol=1e-9)))
print('cent outside rows',d.loc[~d.centroid_within_tract,['GEOID','NAME','centroid_nearest_distance_km','representative_nearest_distance_km','distance_difference_rep_minus_centroid_km']].to_dict('records'))
print('max plus',d.loc[delta.idxmax(),['GEOID','NAME','distance_difference_rep_minus_centroid_km','centroid_nearest_distance_km','representative_nearest_distance_km']].to_dict())
print('max negative',d.loc[delta.idxmin(),['GEOID','NAME','distance_difference_rep_minus_centroid_km','centroid_nearest_distance_km','representative_nearest_distance_km']].to_dict())
print('dist med/p90',d[['centroid_nearest_distance_km','representative_nearest_distance_km']].quantile([.5,.9,.95]).to_string())
print('hospital changes GEOID',sum(d.centroid_nearest_hospital_id!=d.representative_nearest_hospital_id))
print('csv rows cols',d.shape)
