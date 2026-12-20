import os
from pathlib import Path
for env in ['AGENT_WORKSPACE','AGENT_DATA_DIR']:
 p=Path(os.environ[env]); print(env,p, list(p.iterdir())[:20])