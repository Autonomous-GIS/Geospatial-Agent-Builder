import os, pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'places_nyc_tracts.csv')
df=pd.read_csv(p)
print(df.shape)
print(df.columns.tolist())
print(df.head(5).to_string(index=False))
print(df.dtypes.to_string())
