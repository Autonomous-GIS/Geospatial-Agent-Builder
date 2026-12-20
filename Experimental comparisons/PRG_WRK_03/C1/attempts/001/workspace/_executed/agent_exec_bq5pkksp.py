import os,pandas as pd
p=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','county_population.csv']:
 df=pd.read_csv(os.path.join(p,f)); print('\n',f,df.shape); print(df.dtypes); print(df.head(8).to_string(index=False)); print(df.isna().sum().to_dict())
