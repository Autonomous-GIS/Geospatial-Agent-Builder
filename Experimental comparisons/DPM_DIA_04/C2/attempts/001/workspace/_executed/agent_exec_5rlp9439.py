import os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
print('DATA',base)
for p in base.rglob('*'):
    if p.is_file(): print(p.relative_to(base), p.stat().st_size)
