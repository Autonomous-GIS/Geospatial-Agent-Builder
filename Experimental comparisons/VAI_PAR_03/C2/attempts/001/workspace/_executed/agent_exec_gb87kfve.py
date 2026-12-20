import os,pandas as pd
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'threshold_check.csv'
d=pd.read_csv(p)
print(d[d.classification_change=='lost_with_5km'][['GEOID','tract_name','population_est','nearest_open_pa_hospital_name','nearest_distance_km']].to_string(index=False))
print('near cutoffs')
print(d[(d.nearest_distance_km.sub(5).abs()<1)|(d.nearest_distance_km.sub(10).abs()<1)][['GEOID','nearest_distance_km','class_10km','class_5km']].to_string(index=False))
print('CSV cols',d.columns.tolist())
