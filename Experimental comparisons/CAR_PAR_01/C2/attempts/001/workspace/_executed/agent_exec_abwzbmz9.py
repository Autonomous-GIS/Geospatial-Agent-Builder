import pathlib,os
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'_executed/agent_exec_8fm6rn9e.py'
s=p.read_text()
for x in ['fig.suptitle','fig.text(.10,.918','ax=fig.add_axes([.075,.135,.82,.73])','fig.add_axes([.91,.25,.018,.48])']:
 print(x, s.find(x))
