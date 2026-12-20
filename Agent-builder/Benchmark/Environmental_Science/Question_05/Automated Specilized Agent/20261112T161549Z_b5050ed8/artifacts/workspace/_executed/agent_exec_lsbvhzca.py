import os, json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
print('workspace',w)
print('data files:')
for p in sorted(d.rglob('*')):
 if p.is_file(): print(p.relative_to(d),p.stat().st_size)
