import os
print(open(os.environ['AGENT_WORKSPACE']+'/results.csv').readline());
for l in open(os.environ['AGENT_WORKSPACE']+'/results.csv').readlines()[-4:]: print(l.strip())