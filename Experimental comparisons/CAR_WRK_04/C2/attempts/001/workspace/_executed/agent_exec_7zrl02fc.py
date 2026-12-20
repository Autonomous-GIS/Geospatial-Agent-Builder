from pathlib import Path
p=Path('/tmp/gis_run__3tn51v8/workspace/_executed/agent_exec_2at6c7ez.py')
t=p.read_text()
print(t[:200], '\n---TAIL---\n',t[-300:])