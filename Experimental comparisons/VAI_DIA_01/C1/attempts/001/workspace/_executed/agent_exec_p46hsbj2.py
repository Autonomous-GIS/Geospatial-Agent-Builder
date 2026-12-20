import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'_executed','agent_exec_cukb9zzy.py')
s=open(p).read()
exec(compile(s,p,'exec'))