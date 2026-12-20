from pathlib import Path
import os
s=(Path(os.environ['AGENT_WORKSPACE'])/'analysis.py').read_text()
for l in s.splitlines():
 if 'endpoint screen' in l or 'fragmentation/inspection' in l: print(repr(l))