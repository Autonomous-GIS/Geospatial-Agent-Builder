import os, pathlib, pandas as pd, json
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); f=root/'pm25_daily.csv'
# header and a few rows only
x=pd.read_csv(f,nrows=8)
print(x.columns.tolist()); print(x.to_string(index=False)); print('\nDtypes:',x.dtypes.astype(str).to_dict())
