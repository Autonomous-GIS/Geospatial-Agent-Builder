import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'acs_wa.csv'); d=pd.read_csv(p)
print('shape',d.shape);print('columns',list(d.columns));print(d.head(3).to_string(index=False)); print('dtypes',d.dtypes.astype(str).to_dict())