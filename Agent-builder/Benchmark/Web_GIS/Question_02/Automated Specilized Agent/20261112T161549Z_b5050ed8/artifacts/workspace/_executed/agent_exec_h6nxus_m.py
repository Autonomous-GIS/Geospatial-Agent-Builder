import os, json
from pathlib import Path
print('workspace', os.environ.get('AGENT_WORKSPACE'))
print('data', os.environ.get('AGENT_DATA_DIR'))
for base in [Path(os.environ['AGENT_WORKSPACE']), Path(os.environ['AGENT_DATA_DIR'])]:
 print('\n',base)
 for p in sorted(base.rglob('*')):
  if p.is_file(): print(p.relative_to(base), p.stat().st_size)
