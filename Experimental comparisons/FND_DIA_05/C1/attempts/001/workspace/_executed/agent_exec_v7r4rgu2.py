import os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
print('DATA',D)
for p in D.rglob('*'):
 if p.is_file(): print(p.relative_to(D),p.stat().st_size)
