import pandas as pd, os
h=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'))
print(h.groupby(['state','status']).size().to_string()); print('Pinal tracts',sum(pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_az.gpkg'), nrows=0).columns=='X') if False else '')
print('Coordinates bounds open AZ',h[(h.state=='AZ')&(h.status=='OPEN')][['latitude','longitude']].describe().to_string())