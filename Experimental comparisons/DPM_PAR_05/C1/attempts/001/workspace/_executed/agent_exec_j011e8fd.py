import os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); work=Path(os.environ['AGENT_WORKSPACE'])
print('DATA',root)
for p in root.rglob('*'):
 if p.is_file(): print(p.relative_to(root), p.stat().st_size)
print('WORK',work)
