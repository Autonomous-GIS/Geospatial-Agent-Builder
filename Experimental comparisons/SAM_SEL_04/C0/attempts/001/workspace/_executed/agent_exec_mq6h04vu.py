import pandas as pd,os
x=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/acs_pa.csv');print(x[x.GEOID==42027011202].to_string(index=False))