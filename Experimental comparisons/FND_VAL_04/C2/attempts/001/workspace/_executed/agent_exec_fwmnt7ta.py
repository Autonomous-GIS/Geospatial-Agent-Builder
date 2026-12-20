import os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
print('input',root, 'workspace', ws)
for p in root.rglob('*'):
 if p.is_file(): print(p.relative_to(root), p.stat().st_size)
