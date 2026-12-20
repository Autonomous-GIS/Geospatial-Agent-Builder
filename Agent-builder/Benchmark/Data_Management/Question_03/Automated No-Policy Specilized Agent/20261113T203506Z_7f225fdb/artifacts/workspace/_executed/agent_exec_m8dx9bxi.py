import os
from pathlib import Path
for env in ['AGENT_DATA_DIR','AGENT_WORKSPACE']:
 print(env,os.environ.get(env))
root=Path(os.environ['AGENT_DATA_DIR'])
for p in root.rglob('*'):
 if p.is_file(): print(p.relative_to(root),p.stat().st_size)
