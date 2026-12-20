import os
from pathlib import Path
print('DATA', os.environ.get('AGENT_DATA_DIR'))
for p in Path(os.environ['AGENT_DATA_DIR']).rglob('*'):
 if p.is_file(): print(p, p.stat().st_size)