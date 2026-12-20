import pandas as pd, os
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); au=pd.read_csv(W/'audit.csv'); print(au.LINEARID.dtype,au.LINEARID.head().tolist(),au.LINEARID.tail().tolist())
out=pd.read_file if False else None
