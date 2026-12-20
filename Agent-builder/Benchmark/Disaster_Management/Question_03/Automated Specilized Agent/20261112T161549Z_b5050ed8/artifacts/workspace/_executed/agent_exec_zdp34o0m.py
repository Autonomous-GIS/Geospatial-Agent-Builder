import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'_executed','agent_exec_56bjpesq.py')
s=open(p).read()
for line in s.splitlines():
 if "fig.text(.06,.025" in line: print(line)
