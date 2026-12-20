import pandas as pd, os
D=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'tract_distance_sensitivity.csv'))
cols=['centroid_hospital_id','point_on_surface_hospital_id','census_internal_point_hospital_id']
change=D[cols].nunique(axis=1)>1
print('changed',change.sum(),'range median',D.loc[change,'max_minus_min_km'].median(),'mean',D.loc[change,'max_minus_min_km'].mean(),'p90',D.loc[change,'max_minus_min_km'].quantile(.9))
print('overall changed range<=.5',sum(change & (D.max_minus_min_km<=.5)))