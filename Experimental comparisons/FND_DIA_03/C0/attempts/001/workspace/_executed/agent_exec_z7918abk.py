import pandas as pd, os, numpy as np
p=os.path.join(os.environ['AGENT_DATA_DIR'],'acs_fl.csv'); d=pd.read_csv(p)
print(d.shape, d.dtypes.to_dict()); print('nulls',d.isna().sum().to_dict());
mi=d[(d.state==12)&(d.county==86)]
print('miami?',mi.shape); print(mi.head(3).to_string(index=False)); print(mi.tail(3).to_string(index=False)); print('counties',d[d.state==12].county.nunique(), 'unique geoid',d.GEOID.nunique())