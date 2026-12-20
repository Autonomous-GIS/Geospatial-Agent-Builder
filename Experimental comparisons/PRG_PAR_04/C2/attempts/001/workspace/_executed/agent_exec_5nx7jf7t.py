from pathlib import Path
p=Path('_executed/agent_exec_whlsrlqt.py'); s=p.read_text()
for i,l in enumerate(s.splitlines()[132:141],133): print(i,repr(l))