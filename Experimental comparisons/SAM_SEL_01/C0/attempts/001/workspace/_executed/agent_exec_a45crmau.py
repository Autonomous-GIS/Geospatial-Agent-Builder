import pandas as pd, os
c=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'acs_wa.csv'))
print(c.shape)
print(c.columns.tolist())
print(c.head(2).to_string(index=False,max_cols=20))
print(c.dtypes.to_string())