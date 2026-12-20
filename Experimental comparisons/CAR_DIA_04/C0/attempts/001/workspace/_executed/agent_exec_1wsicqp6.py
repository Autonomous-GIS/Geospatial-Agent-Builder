import os,pandas as pd
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'acs_az.csv'))
print(x.state.unique(), x.county.unique()); print(x[x.NAME.str.contains('Pima',case=False)].head().to_string(index=False)); print(x.tail(3).to_string(index=False))