import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv')
with open(p) as f:
 for _ in range(9): print(f.readline().strip())
