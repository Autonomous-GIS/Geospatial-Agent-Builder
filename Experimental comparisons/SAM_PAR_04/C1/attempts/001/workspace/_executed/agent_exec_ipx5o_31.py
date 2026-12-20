import os,pandas as pd
p=os.environ['AGENT_WORKSPACE']+'/results.csv'; d=pd.read_csv(p); print(d.to_string(index=False)); print('words note pending')