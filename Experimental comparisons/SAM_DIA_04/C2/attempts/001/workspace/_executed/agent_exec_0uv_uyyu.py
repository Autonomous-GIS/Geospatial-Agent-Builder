import os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
print('DATA',p); print('WORK',w)
for f in p.rglob('*'):
 if f.is_file(): print(f.relative_to(p), f.stat().st_size)
