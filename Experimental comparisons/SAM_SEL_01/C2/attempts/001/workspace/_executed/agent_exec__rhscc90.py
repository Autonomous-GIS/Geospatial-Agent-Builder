import json,os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'king_spatial_pattern.json';j=json.loads(p.read_text())
print(j['global_test']['spatial_weights'])