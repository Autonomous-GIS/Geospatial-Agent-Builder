import pandas as pd, os
x=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv'))
print(x.isna().sum().to_dict())