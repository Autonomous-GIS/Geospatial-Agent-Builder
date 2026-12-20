import os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
print('DATA',p, 'WORK',w)
for x in p.rglob('*'):
    if x.is_file(): print(x.relative_to(p), x.stat().st_size)
