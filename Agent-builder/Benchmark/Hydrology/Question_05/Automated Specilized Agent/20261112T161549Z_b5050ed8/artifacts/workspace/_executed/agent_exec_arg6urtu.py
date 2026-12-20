import os, json
from pathlib import Path
root=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
print('workspace',root)
print('data',data)
print('data files:')
for p in sorted(data.rglob('*')):
    if p.is_file(): print(p.relative_to(data),p.stat().st_size)
print('workspace files:')
for p in sorted(root.rglob('*')):
    if p.is_file(): print(p.relative_to(root),p.stat().st_size)
