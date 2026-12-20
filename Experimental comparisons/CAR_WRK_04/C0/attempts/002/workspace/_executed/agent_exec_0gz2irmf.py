import os,pandas as pd
h=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/hospitals.csv');
print(h[(h.state=='PA') & (h.status=='OPEN') & (h.county.isin(['Centre','Clearfield','Clinton','Mifflin','Union','Huntingdon']))][['name','county','latitude','longitude','type']].to_string(index=False))