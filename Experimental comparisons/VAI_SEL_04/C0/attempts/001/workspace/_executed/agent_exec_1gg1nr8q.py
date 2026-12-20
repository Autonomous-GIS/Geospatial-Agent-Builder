import os,pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
print(os.path.getsize(p)); df=pd.read_csv(p,nrows=5); print(df.to_string()); print(df.columns.tolist())