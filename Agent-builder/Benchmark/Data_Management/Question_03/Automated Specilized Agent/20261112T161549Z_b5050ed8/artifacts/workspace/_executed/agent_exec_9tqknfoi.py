import os
from pathlib import Path
for k in ['AGENT_WORKSPACE','AGENT_DATA_DIR','AGENT_PROJECT_ROOT']:
 print(k, os.environ.get(k))
root=Path(os.environ['AGENT_DATA_DIR'])
for p in root.rglob('*'):
 if p.is_file(): print(p.relative_to(root), p.stat().st_size)
