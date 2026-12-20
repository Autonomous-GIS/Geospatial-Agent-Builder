import os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
print('DATA', [(p.name, p.stat().st_size) for p in root.iterdir()])
print('WORKSPACE', list(ws.iterdir()))