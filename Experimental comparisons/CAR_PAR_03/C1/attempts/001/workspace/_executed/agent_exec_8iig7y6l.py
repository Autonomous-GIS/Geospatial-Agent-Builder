import pandas as pd,os
f=os.path.join(os.environ['AGENT_DATA_DIR'],'acs_az.csv'); d=pd.read_csv(f,nrows=0); print(d.columns.tolist()); print(pd.read_csv(f,dtype=str).head(3).to_string(index=False))