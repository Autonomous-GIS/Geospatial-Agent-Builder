import os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); print(root); print([(p.name, p.stat().st_size) for p in root.rglob('*') if p.is_file()][:100])