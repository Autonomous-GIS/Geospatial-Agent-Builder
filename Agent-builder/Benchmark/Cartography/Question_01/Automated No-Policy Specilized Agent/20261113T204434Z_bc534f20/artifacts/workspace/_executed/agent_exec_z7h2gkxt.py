import os
from pathlib import Path
for env in ['AGENT_WORKSPACE','AGENT_DATA_DIR','AGENT_PROJECT_ROOT']:
 print(env, os.getenv(env))
base=Path(os.getenv('AGENT_DATA_DIR'))
print('DATA FILES')
for p in base.rglob('*'):
 if p.is_file(): print(p.relative_to(base),p.stat().st_size)
