import os,pandas as pd
h=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/hospitals.csv'); print('unique PA name',h[h.state=='PA'].name.nunique(),h[h.state=='PA'].name.value_counts().to_dict());
