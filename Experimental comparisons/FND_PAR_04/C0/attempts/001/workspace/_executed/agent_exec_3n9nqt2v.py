import os, pandas as pd
w=os.environ['AGENT_WORKSPACE']; f=os.path.join(w,'road_development_sensitivity.csv'); d=pd.read_csv(f)
print(d.to_string(index=False)); print('files',os.listdir(w))