import os,sys
sys.path.insert(0,os.environ['AGENT_WORKSPACE'])
from analysis import run
from pathlib import Path
out,qa=run(Path(os.environ['AGENT_DATA_DIR']),Path(os.environ['AGENT_WORKSPACE']))
print(out,qa)
import pandas as pd
x=pd.read_csv(out)
print(x.shape,x.GEOID.nunique(),x.nearest_road_distance_m.describe().to_dict())
print(x.nearest_road_county_geoid.value_counts().to_dict())
print(x.nsmallest(3,'nearest_road_distance_m')[['GEOID','nearest_road_distance_m']].to_string(index=False))
print(x.nlargest(3,'nearest_road_distance_m')[['GEOID','nearest_road_distance_m']].to_string(index=False))