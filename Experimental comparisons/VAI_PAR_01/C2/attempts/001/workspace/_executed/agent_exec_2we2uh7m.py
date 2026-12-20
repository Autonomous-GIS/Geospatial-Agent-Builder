import os,json
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'skill_task_state.json'; s=json.loads(p.read_text())
print(s['definitions'])
