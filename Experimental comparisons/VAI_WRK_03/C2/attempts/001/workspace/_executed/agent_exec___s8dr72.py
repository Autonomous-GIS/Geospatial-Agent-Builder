import os,pandas as pd,json
root=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','county_population.csv']:
 p=os.path.join(root,f); d=pd.read_csv(p); print('\n',f,d.shape); print(d.dtypes.to_string()); print(d.head(4).to_string(index=False)); print('nulls',d.isna().sum().to_dict())
