import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'; t=open(p).read(); i=t.index('**Comparison.**'); print(repr(t[i:i+500]))