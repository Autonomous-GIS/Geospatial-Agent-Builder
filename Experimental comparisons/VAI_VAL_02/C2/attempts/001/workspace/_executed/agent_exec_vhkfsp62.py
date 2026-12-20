from pathlib import Path
p=Path('/tmp/gis_run_xwxgt_9l/workspace/_executed/agent_exec_ei0x_1fd.py')
s=p.read_text()
for i,l in enumerate(s.splitlines(),1):
 if 75<=i<=107: print(i,l)
