import os
from pathlib import Path
print('DATA',os.environ.get('AGENT_DATA_DIR'),'WORK',os.environ.get('AGENT_WORKSPACE'))
for p in Path(os.environ['AGENT_DATA_DIR']).rglob('*'):
 if p.is_file(): print(p.relative_to(os.environ['AGENT_DATA_DIR']), p.stat().st_size)
