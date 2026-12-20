from pathlib import Path
import os
m=(Path(os.environ['AGENT_WORKSPACE'])/'map_methods.md').read_text()
for l in m.splitlines():
 if 'point coordinates' in l: print(l)