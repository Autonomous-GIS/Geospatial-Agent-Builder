import os
from pathlib import Path
print('workspace',os.environ.get('AGENT_WORKSPACE'))
print('data',os.environ.get('AGENT_DATA_DIR'))
for p in [Path(os.environ['AGENT_DATA_DIR']),Path(os.environ['AGENT_WORKSPACE'])]:
 print('\n',p)
 for x in list(p.iterdir())[:30]: print(x.name, 'dir' if x.is_dir() else x.stat().st_size)
