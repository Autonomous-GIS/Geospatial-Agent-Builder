import os
from pathlib import Path
print('workspace',os.environ.get('AGENT_WORKSPACE'))
print('data',os.environ.get('AGENT_DATA_DIR'))
for p in Path(os.environ['AGENT_DATA_DIR']).rglob('*'):
 print(p.relative_to(os.environ['AGENT_DATA_DIR']))