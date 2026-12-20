import os,pandas as pd
h=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/hospitals.csv')
print(h[(h.state=='PA')&(h.county=='Centre')&(h.status=='OPEN')][['hospital_id','name','latitude','longitude','beds','type','status']].to_string(index=False))