import os,pandas as pd
p=os.path.join(os.environ['AGENT_WORKSPACE'],'boundary_diagnosis.csv'); d=pd.read_csv(p); print(d[['metric','value']].to_string(index=False)); print('words note TBD')