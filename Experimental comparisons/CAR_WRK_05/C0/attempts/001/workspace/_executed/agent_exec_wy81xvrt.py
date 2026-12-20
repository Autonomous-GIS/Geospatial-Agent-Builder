import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'_executed','agent_exec_5e94c39m.py')
s=open(p).read(); s=s.replace("open(os.path.join(ws,'analysis.py'),'w').write(script)","ws=os.environ['AGENT_WORKSPACE']\nopen(os.path.join(ws,'analysis.py'),'w').write(script)")
open(p,'w').write(s); exec(compile(s,p,'exec'))