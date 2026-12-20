import os, json
from pathlib import Path
root=Path(os.environ.get('AGENT_DATA_DIR',''))
ws=Path(os.environ.get('AGENT_WORKSPACE',''))
print('DATA',root)
print('WORKSPACE',ws)
print('DATA files:',[(str(p.relative_to(root)),p.stat().st_size) for p in root.rglob('*') if p.is_file()][:100])
print('WS files:',[(str(p.relative_to(ws)),p.stat().st_size) for p in ws.rglob('*') if p.is_file()][:30])