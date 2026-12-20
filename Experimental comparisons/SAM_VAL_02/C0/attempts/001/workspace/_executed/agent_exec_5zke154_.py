import pandas as pd, os
h=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'))
print(h.shape); print(h.columns.tolist()); print(h.head(8).to_string(index=False)); print(h.dtypes.to_dict()); print(h.isna().sum().to_dict())