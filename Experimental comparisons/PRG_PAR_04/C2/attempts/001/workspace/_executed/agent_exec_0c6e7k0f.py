from pathlib import Path
l=Path('_executed/agent_exec_whlsrlqt.py').read_text().splitlines()[135]
x=l[l.find("note +="):l.find("Statistics")]
print(repr(x), list(x[-8:]), len(x)-len(x.rstrip('\\')))
