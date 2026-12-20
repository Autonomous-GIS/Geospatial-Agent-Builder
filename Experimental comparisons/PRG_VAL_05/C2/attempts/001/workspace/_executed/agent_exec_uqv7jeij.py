import os
from pathlib import Path
for base in [os.environ.get('AGENT_DATA_DIR'), os.environ.get('AGENT_WORKSPACE')]:
 print(base)
 for p in list(Path(base).rglob('*'))[:80]:
  print(p.relative_to(base), 'DIR' if p.is_dir() else f'{p.stat().st_size} bytes')