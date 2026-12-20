import os, pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'_executed/agent_exec_wla9954z.py'
s=p.read_text(); exec('import os\n'+s)
print('written')