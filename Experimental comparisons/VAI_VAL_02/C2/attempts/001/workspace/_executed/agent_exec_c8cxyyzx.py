import os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
print('data',p)
for x in p.iterdir(): print(x.name, x.is_dir(), x.stat().st_size if x.is_file() else '')