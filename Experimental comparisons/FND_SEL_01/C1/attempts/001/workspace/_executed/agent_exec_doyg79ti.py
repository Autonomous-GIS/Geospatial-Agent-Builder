import os,pandas as pd
w=os.environ['AGENT_WORKSPACE']; b=os.environ['AGENT_DATA_DIR']
print(pd.read_csv(b+'/hospitals.csv',dtype={'hospital_id':'string'}).loc[lambda x:x.county.eq('Centre'),['hospital_id','name','type','status']].to_string(index=False))
print(open(w+'/tract_proximity.csv').read().splitlines()[:3])
