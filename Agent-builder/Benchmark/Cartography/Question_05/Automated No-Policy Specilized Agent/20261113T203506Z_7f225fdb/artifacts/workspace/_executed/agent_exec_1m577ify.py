import os, json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
print('workspace',[(p.name,p.stat().st_size) for p in w.iterdir()])
print('data',[(p.name,p.stat().st_size) for p in d.iterdir()])