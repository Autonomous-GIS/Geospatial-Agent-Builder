import pandas as pd, pathlib, os
h=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv')
print('sources',h.source.value_counts().head(10).to_dict())
print(h[h.state=='AZ'].source.value_counts().to_dict())
