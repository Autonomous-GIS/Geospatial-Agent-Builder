import os,pandas as pd
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(p/'road_length_diagnosis.csv'); print(d.to_string(index=False))
