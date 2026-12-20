import pandas as pd,os
from pathlib import Path
h=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv'); x=h[(h.state=='TX')&(h.status=='OPEN')]
print(x.name.nunique(dropna=False),x.name.value_counts(dropna=False).head().to_dict())
print(x.type.value_counts().head().to_dict())
