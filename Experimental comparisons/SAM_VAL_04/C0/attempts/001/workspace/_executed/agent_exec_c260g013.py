import pandas as pd, os
f=os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv')
df=pd.read_csv(f)
print(df.shape); print(df.columns.tolist()); print(df.dtypes.to_string()); print(df.head(8).to_string(index=False));
for c in df.columns:
 if df[c].nunique()<30: print(c,df[c].value_counts(dropna=False).head(30).to_dict())