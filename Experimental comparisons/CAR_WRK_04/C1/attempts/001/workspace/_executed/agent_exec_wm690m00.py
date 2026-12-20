import os,pandas as pd
h=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv')); print(h[(h.state=='PA')&(h.status=='OPEN')][['hospital_id','county','latitude','longitude','type','name']].to_string(index=False))
