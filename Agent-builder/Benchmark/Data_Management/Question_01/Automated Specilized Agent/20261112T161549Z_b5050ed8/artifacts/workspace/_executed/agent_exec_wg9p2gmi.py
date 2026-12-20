import os
from pathlib import Path
root=Path(os.environ.get('AGENT_DATA_DIR',''))
print('DATA',root)
for p in sorted(root.rglob('*')):
    if p.is_file(): print(p.relative_to(root), p.stat().st_size)
