import os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR']); print(p); print([(x.name, x.stat().st_size) for x in p.iterdir()])