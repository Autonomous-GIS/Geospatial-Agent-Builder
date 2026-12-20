from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'methods.md';t=p.read_text();print(t[t.index('Queen contiguity'):t.index('## Local context')])