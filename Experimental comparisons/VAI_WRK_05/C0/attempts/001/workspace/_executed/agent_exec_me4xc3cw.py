import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv')
with open(p) as f:
 for i in range(4): print(repr(f.readline()[:500]))