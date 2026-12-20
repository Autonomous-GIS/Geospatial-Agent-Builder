import os, json
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
print('DATA',root)
for p in sorted(root.rglob('*')):
    if p.is_file(): print(p.relative_to(root), p.stat().st_size)
print('WORKSPACE',ws)
