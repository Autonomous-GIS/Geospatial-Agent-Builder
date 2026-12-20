import os
from pathlib import Path
for base in [os.environ.get('AGENT_DATA_DIR'), os.environ.get('AGENT_WORKSPACE')]:
 print('\n',base)
 for p in Path(base).rglob('*'):
  if p.is_file(): print(p.relative_to(base), p.stat().st_size)
