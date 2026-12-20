import os
from pathlib import Path
for var in ['AGENT_DATA_DIR','AGENT_WORKSPACE','AGENT_PROJECT_ROOT']:
 print(var, os.environ.get(var))
base=Path(os.environ['AGENT_DATA_DIR'])
for p in sorted(base.rglob('*')):
 if p.is_file(): print(p.relative_to(base), p.stat().st_size)
