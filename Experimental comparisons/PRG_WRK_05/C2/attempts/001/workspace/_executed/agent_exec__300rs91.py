import pandas as pd,os
from pathlib import Path
h=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv'); x=h[(h.state=='TX')&(h.status=='OPEN')]
print(x.type.value_counts(dropna=False).to_string())
