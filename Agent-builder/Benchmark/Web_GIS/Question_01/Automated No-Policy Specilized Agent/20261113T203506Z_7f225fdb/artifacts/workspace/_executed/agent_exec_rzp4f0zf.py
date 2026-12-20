import os
from pathlib import Path
for env in ['AGENT_WORKSPACE','AGENT_DATA_DIR','AGENT_PROJECT_ROOT']:
 print(env, os.getenv(env))
root=Path(os.getenv('AGENT_DATA_DIR',''))
print('data files:')
for p in list(root.rglob('*'))[:100]:
 if p.is_file(): print(p.relative_to(root), p.stat().st_size)
