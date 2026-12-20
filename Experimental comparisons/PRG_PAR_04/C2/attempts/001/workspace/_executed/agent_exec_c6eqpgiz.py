from pathlib import Path
s=Path('_executed/agent_exec_whlsrlqt.py').read_text()
for i,l in enumerate(s.splitlines()[120:145],121): print(i,repr(l))