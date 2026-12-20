import os,pandas as pd
x=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/acs_pa.csv'); print(x.dtypes); print(x[x.GEOID.astype(str).str.startswith('42027')].head(3).to_string(index=False));