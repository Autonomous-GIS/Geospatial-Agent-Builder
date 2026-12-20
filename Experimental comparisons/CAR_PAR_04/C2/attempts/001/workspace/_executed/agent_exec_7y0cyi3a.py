import os,pandas as pd,json, pathlib
base=pathlib.Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(base/'hospitals.csv')
print(df.shape); print(df.columns.tolist()); print(df.dtypes.to_string()); print(df.head(4).to_string())
print('\nstatus',df['STATUS'].value_counts(dropna=False).head(20) if 'STATUS' in df else '')
