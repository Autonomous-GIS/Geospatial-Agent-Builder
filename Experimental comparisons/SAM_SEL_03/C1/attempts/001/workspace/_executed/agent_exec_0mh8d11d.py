import os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); print(root); print('\n'.join(str(p) for p in root.iterdir()))