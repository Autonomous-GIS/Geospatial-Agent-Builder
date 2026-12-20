import os, json
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
print('DATA', str(root)); print('WORKSPACE',str(ws))
for p in root.rglob('*'):
    if p.is_file(): print(p.relative_to(root), p.stat().st_size)
