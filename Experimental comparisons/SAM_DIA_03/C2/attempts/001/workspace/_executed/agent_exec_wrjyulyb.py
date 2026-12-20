import os,pandas as pd
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); r=pd.read_csv(w/'results.csv')
print('shape',r.shape,'columns',r.columns.tolist())
print(r.loc[r.distance_reduction_including_pa_km>0,['GEOID','county_nearest_hospital_id','county_nearest_distance_km','pa_nearest_hospital_id','pa_nearest_hospital_county','pa_nearest_distance_km','distance_reduction_including_pa_km']].to_string(index=False))
print('counts',r.nearest_hospital_changed.value_counts().to_dict())
