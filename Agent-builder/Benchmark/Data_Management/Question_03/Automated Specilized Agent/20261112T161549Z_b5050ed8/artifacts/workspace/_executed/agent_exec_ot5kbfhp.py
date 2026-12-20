import os
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
for p in sorted(W.iterdir()):
 if p.is_file(): print(p.name,p.stat().st_size)
