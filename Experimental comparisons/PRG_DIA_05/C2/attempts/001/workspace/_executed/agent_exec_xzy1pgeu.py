import os,pandas as pd,numpy as np,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); x=pd.read_csv(w/'results.csv',dtype={'GEOID':str,'nearest_hospital_id':str})
print('n',len(x),'unique geoid',x.GEOID.nunique(),'dist km min median max',x.distance_km.min(),x.distance_km.median(),x.distance_km.max(),'ties',x.tied_nearest_count.value_counts().to_dict(),'missing',x.isna().sum().to_dict())
print(x.loc[x.GEOID.isin(['04013612600','04019003400','04013040532','04013104205']),['GEOID','nearest_hospital_id','distance_km','second_hospital_id','second_distance_km']].to_string(index=False))
print('files',[(p.name,p.stat().st_size) for p in [w/'results.csv',w/'analysis.py',w/'test_analysis.py']])
