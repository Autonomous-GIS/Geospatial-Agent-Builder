import os,pandas as pd
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'threshold_check.csv'; d=pd.read_csv(p)
print(d[d.classification_change=='lost_with_5km'][['GEOID','tract_name','population_est','nearest_hospital_county','nearest_hospital_type','nearest_distance_km']].to_string(index=False))
print('stats',d.groupby('classification_change').agg(n=('GEOID','size'),pop=('population_est','sum')).to_dict('index'))
print('shares',70402/158576,115416/158576,45014/158576,45014/115416)
print('round near issue count exact close',((d.nearest_distance_km.round(3)==5)|(d.nearest_distance_km.round(3)==10)).sum())
