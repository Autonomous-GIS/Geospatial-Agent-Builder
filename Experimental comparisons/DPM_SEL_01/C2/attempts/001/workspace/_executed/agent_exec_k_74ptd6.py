import pandas as pd, os, pathlib
p=pathlib.Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(p/'hospitals.csv');
for hid in [177585542,7885739]:
 r=d[d.hospital_id==hid].iloc[0];print(r.to_dict())
