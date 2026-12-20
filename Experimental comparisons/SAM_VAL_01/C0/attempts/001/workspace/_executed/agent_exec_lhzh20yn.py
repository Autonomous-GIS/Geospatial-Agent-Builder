import os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); print(base)
for p in base.iterdir(): print(p.name, p.stat().st_size if p.is_file() else 'DIR')