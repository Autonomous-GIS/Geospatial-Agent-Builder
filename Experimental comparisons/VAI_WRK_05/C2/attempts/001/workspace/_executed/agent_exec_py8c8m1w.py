import pandas as pd,os
h=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/hospitals.csv'); print(h.state.value_counts().to_dict())