import os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
print('workspace',w)
print('data',d)
for base in [d,w]:
 print('\n',base)
 for p in base.rglob('*'):
  if p.is_file(): print(p.relative_to(base),p.stat().st_size)
