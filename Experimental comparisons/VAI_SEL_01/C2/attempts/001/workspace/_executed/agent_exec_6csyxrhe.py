import os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
print('data dir',p)
for x in p.rglob('*'):
 if x.is_file(): print(x.relative_to(p), x.stat().st_size)
